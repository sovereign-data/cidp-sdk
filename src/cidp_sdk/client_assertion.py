"""``private_key_jwt`` client authentication (RFC 7523 section 2.2, OpenID Connect Core section 9).

A service principal signs a short assertion with its private key instead of sending a client secret. The rules are
CIDP's IdP's (dp-idp ``crates/cidp-jose/src/assertion.rs`` and ``crates/cidp-oidc/src/client_auth.rs``):

- ``alg`` is ``RS256``, ``PS256`` or ``ES256``: RSA of 2048 to 4096 bits, or EC P-256. Never ``none`` or ``HS*``.
- ``iss`` and ``sub`` are the client id; ``aud`` is the issuer (the token endpoint is accepted too, but the IdP logs
  any ``aud`` other than the issuer alone); ``jti`` is new for every request (the IdP refuses a replay); ``exp`` is at
  most 300 seconds after ``iat``. This module signs for 60 seconds.
- ``kid`` names the registered key. Without it the IdP accepts the assertion only when the client has exactly one key.
- The public key is registered with the admin API as one public JWK with a ``kid``:
  ``POST /admin/v1/clients/{id}/keys``, or ``credential: {"jwk": ...}`` when the client is created.

The private key, its PEM and the assertions never reach a log, a ``repr`` or an error. The ``cryptography`` package
(Apache-2.0 OR BSD-3-Clause) does the signing: install the ``keys`` extra, ``cidp-sdk[keys]``.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import stat
import time
import warnings
from collections.abc import Callable
from pathlib import Path
from typing import Any

from cidp_sdk.errors import ConfigError

CLIENT_ASSERTION_TYPE = "urn:ietf:params:oauth:client-assertion-type:jwt-bearer"
ALGORITHMS = ("RS256", "PS256", "ES256")
LIFETIME = 60  # seconds; the IdP accepts at most MAX_LIFETIME
MAX_LIFETIME = 300
MIN_RSA_BITS = 2048
MAX_RSA_BITS = 4096
MAX_KID_BYTES = 255


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _int_bytes(value: int, length: int | None = None) -> bytes:
    length = length or max(1, (value.bit_length() + 7) // 8)
    return value.to_bytes(length, "big")


def _crypto() -> Any:
    try:
        from cryptography.hazmat.primitives import serialization
    except ImportError:
        raise ConfigError(
            "private_key_jwt needs the cryptography package: install cidp-sdk[keys]", code="no_cryptography"
        ) from None
    return serialization


def _check_kid(kid: str | None) -> str | None:
    if kid is None:
        return None
    if not isinstance(kid, str) or not kid or len(kid.encode()) > MAX_KID_BYTES:
        raise ConfigError(f"The key id must be 1 to {MAX_KID_BYTES} bytes", code="invalid_key_id")
    return kid


class PrivateKeyJwt:
    """Signs a fresh client assertion for each token request. Holds the private key in memory only."""

    def __init__(self, client_id: str, private_key: bytes | str, *, kid: str | None = None, alg: str | None = None,
                 password: bytes | None = None, clock: Callable[[], float] = time.time):  # fmt: skip
        if not client_id:
            raise ConfigError("private_key_jwt needs a client id", code="no_client_id")
        serialization = _crypto()
        from cryptography.hazmat.primitives.asymmetric import ec, rsa

        pem = private_key.encode() if isinstance(private_key, str) else private_key
        try:
            key = serialization.load_pem_private_key(pem, password=password)
        except (ValueError, TypeError):
            # The library's message may describe the key: give a fixed one.
            raise ConfigError("The private key is not a readable PEM private key (unencrypted, or pass password=)",
                              code="invalid_private_key") from None  # fmt: skip
        if isinstance(key, rsa.RSAPrivateKey):
            if not MIN_RSA_BITS <= key.key_size <= MAX_RSA_BITS:
                raise ConfigError(f"An RSA client key must have {MIN_RSA_BITS} to {MAX_RSA_BITS} bits",
                                  code="invalid_private_key")  # fmt: skip
            alg = alg or "RS256"
            if alg not in ("RS256", "PS256"):
                raise ConfigError("An RSA client key signs with RS256 or PS256", code="invalid_algorithm")
        elif isinstance(key, ec.EllipticCurvePrivateKey):
            if not isinstance(key.curve, ec.SECP256R1):
                raise ConfigError("An EC client key must be on P-256", code="invalid_private_key")
            alg = alg or "ES256"
            if alg != "ES256":
                raise ConfigError("An EC P-256 client key signs with ES256", code="invalid_algorithm")
        else:
            raise ConfigError("The client key must be RSA (2048 to 4096 bits) or EC P-256", code="invalid_private_key")
        self.client_id = client_id
        self.kid = _check_kid(kid)
        self.alg = alg
        self._key: Any = key
        self._clock = clock

    @classmethod
    def from_file(cls, client_id: str, path: str | os.PathLike[str], *, kid: str | None = None,
                  alg: str | None = None, password: bytes | None = None,
                  clock: Callable[[], float] = time.time) -> PrivateKeyJwt:  # fmt: skip
        """Read a PEM private key file. Warns when group or others may read it."""
        p = Path(path).expanduser()
        try:
            mode = p.stat().st_mode
            pem = p.read_bytes()
        except OSError as e:
            raise ConfigError(f"The private key file {p} could not be read ({type(e).__name__})",
                              code="private_key_unreadable") from None  # fmt: skip
        if os.name == "posix" and stat.S_IMODE(mode) & 0o077:
            warnings.warn(f"{p} may be read by others: run `chmod 600 {p}`", RuntimeWarning, stacklevel=2)
        return cls(client_id, pem, kid=kid, alg=alg, password=password, clock=clock)

    def __repr__(self) -> str:
        return f"PrivateKeyJwt(client_id={self.client_id!r}, kid={self.kid!r}, alg={self.alg!r})"

    def _sign(self, data: bytes) -> bytes:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import ec, padding
        from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

        if self.alg == "RS256":
            return self._key.sign(data, padding.PKCS1v15(), hashes.SHA256())
        if self.alg == "PS256":
            # RFC 7518 section 3.5: the salt is as long as the hash.
            pss = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH)
            return self._key.sign(data, pss, hashes.SHA256())
        # ES256: JWS wants r || s, 32 bytes each, not DER (RFC 7518 section 3.4).
        r, s = decode_dss_signature(self._key.sign(data, ec.ECDSA(hashes.SHA256())))
        return _int_bytes(r, 32) + _int_bytes(s, 32)

    def assertion(self, audience: str) -> str:
        """A new signed assertion for ``audience`` (the issuer): new ``jti``, ``exp`` 60 seconds after ``iat``."""
        now = int(self._clock())
        header: dict[str, str] = {"alg": self.alg, "typ": "JWT"}
        if self.kid:
            header["kid"] = self.kid
        claims = {
            "iss": self.client_id,
            "sub": self.client_id,
            "aud": audience,
            "jti": secrets.token_urlsafe(32),
            "iat": now,
            "exp": now + LIFETIME,
        }
        signing_input = ".".join(_b64(json.dumps(x, separators=(",", ":")).encode()) for x in (header, claims))
        return signing_input + "." + _b64(self._sign(signing_input.encode()))

    def form(self, audience: str) -> dict[str, str]:
        """The token request's client authentication parameters, with a new assertion."""
        return {
            "client_id": self.client_id,
            "client_assertion_type": CLIENT_ASSERTION_TYPE,
            "client_assertion": self.assertion(audience),
        }

    def public_jwk(self) -> dict[str, str]:
        """The public key as a JWK to register (public members, ``kid``, ``alg``, ``use: sig``)."""
        return public_jwk(self._key, kid=self.kid, alg=self.alg)


def thumbprint(jwk: dict[str, str]) -> str:
    """The RFC 7638 SHA-256 thumbprint of a public JWK: a stable default ``kid``."""
    members = ("e", "kty", "n") if jwk["kty"] == "RSA" else ("crv", "kty", "x", "y")
    canonical = json.dumps({k: jwk[k] for k in members}, separators=(",", ":"), sort_keys=True)
    return _b64(hashlib.sha256(canonical.encode()).digest())


def public_jwk(key: Any, *, kid: str | None = None, alg: str | None = None) -> dict[str, str]:
    """The public JWK of a private (or public) RSA or EC P-256 key; ``kid`` defaults to its RFC 7638 thumbprint."""
    _crypto()
    from cryptography.hazmat.primitives.asymmetric import ec, rsa

    pub = key.public_key() if hasattr(key, "public_key") else key
    jwk: dict[str, str]
    if isinstance(pub, rsa.RSAPublicKey):
        numbers = pub.public_numbers()
        jwk = {"kty": "RSA", "n": _b64(_int_bytes(numbers.n)), "e": _b64(_int_bytes(numbers.e))}
        alg = alg or "RS256"
    elif isinstance(pub, ec.EllipticCurvePublicKey) and isinstance(pub.curve, ec.SECP256R1):
        numbers = pub.public_numbers()
        jwk = {"kty": "EC", "crv": "P-256", "x": _b64(_int_bytes(numbers.x, 32)), "y": _b64(_int_bytes(numbers.y, 32))}
        alg = alg or "ES256"
    else:
        raise ConfigError("The client key must be RSA or EC P-256", code="invalid_private_key")
    jwk["kid"] = _check_kid(kid) or thumbprint(jwk)
    jwk["alg"] = alg
    jwk["use"] = "sig"
    return jwk


def generate(alg: str = "ES256", *, bits: int = 3072) -> tuple[bytes, Any]:
    """A new key pair for ``alg``: the private key as unencrypted PKCS#8 PEM, and the key object."""
    serialization = _crypto()
    from cryptography.hazmat.primitives.asymmetric import ec, rsa

    if alg == "ES256":
        key: Any = ec.generate_private_key(ec.SECP256R1())
    elif alg in ("RS256", "PS256"):
        if not MIN_RSA_BITS <= bits <= MAX_RSA_BITS:
            raise ConfigError(f"RSA keys have {MIN_RSA_BITS} to {MAX_RSA_BITS} bits", code="invalid_key_size")
        key = rsa.generate_private_key(public_exponent=65537, key_size=bits)
    else:
        raise ConfigError(f"alg is one of {', '.join(ALGORITHMS)}", code="invalid_algorithm")
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                            serialization.NoEncryption())  # fmt: skip
    return pem, key
