"""``private_key_jwt`` (RFC 7523 section 2.2): assertions as dp-idp's ``cidp-jose/src/assertion.rs`` checks them.

Every key is generated here, at test time; none is in the repository.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import stat
from urllib.parse import parse_qs

import httpx
import pytest
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from typer.testing import CliRunner

from cidp_sdk import CIDPClient, ConfigError, PrivateKeyJwt, cli
from cidp_sdk.auth import TOKEN_EXCHANGE_GRANT_TYPE, ClientCredentials, UpstreamTokenExchange
from cidp_sdk.client_assertion import CLIENT_ASSERTION_TYPE, LIFETIME, MAX_LIFETIME, generate, public_jwk, thumbprint
from cidp_sdk.config import resolve

HOST = "https://portal.example.org"
ISSUER = "https://idp.example.org/t/default"
TOKEN_URL = f"{ISSUER}/oauth2/token"
CLIENT_ID = "svc-project-etl"
SECRET = "confidential-client-secret-value"
ACCESS = "eyJ.cidp-access-token.sig"
NOW = 1_800_000_000
PRIVATE_MEMBERS = {"d", "p", "q", "dp", "dq", "qi", "oth", "k"}


def b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def verify(token: str, public_key) -> tuple[dict, dict]:
    """An independent JWS check with the public key: header and claims, or ``InvalidSignature``."""
    h, p, s = token.split(".")
    header, claims, sig = json.loads(b64d(h)), json.loads(b64d(p)), b64d(s)
    data = f"{h}.{p}".encode()
    if header["alg"] == "RS256":
        public_key.verify(sig, data, padding.PKCS1v15(), hashes.SHA256())
    elif header["alg"] == "PS256":
        public_key.verify(sig, data, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32), hashes.SHA256())
    elif header["alg"] == "ES256":
        assert len(sig) == 64
        der = encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big"))
        public_key.verify(der, data, ec.ECDSA(hashes.SHA256()))
    else:  # pragma: no cover
        raise AssertionError(header["alg"])
    return header, claims


@pytest.fixture(scope="module")
def keys() -> dict[str, tuple[bytes, object]]:
    return {"ES256": generate("ES256"), "RS256": generate("RS256", bits=2048), "PS256": generate("PS256", bits=2048)}


@pytest.mark.parametrize("alg", ["ES256", "RS256", "PS256"])
def test_assertion_verifies_with_the_public_key_and_has_the_idp_claims(keys, alg):
    pem, key = keys[alg]
    signer = PrivateKeyJwt(CLIENT_ID, pem, kid="k1", alg=alg, clock=lambda: NOW + 0.7)
    header, claims = verify(signer.assertion(ISSUER), key.public_key())
    # assertion.rs:37-48 algorithms; compact.rs: no crit
    assert header == {"alg": alg, "typ": "JWT", "kid": "k1"}
    # assertion.rs check_claims: iss = sub = client_id, aud the issuer, exp, iat, jti
    assert claims["iss"] == claims["sub"] == CLIENT_ID
    assert claims["aud"] == ISSUER
    assert claims["iat"] == NOW
    assert claims["exp"] - claims["iat"] == LIFETIME <= MAX_LIFETIME
    assert isinstance(claims["jti"], str) and len(claims["jti"]) >= 32
    assert set(claims) == {"iss", "sub", "aud", "jti", "iat", "exp"}


def test_wrong_key_does_not_verify(keys):
    signer = PrivateKeyJwt(CLIENT_ID, keys["ES256"][0])
    other = ec.generate_private_key(ec.SECP256R1())
    with pytest.raises(InvalidSignature):
        verify(signer.assertion(ISSUER), other.public_key())


def test_every_assertion_has_a_new_jti_and_no_kid_unless_given(keys):
    signer = PrivateKeyJwt(CLIENT_ID, keys["ES256"][0])
    tokens = [signer.assertion(ISSUER) for _ in range(5)]
    jtis = {json.loads(b64d(t.split(".")[1]))["jti"] for t in tokens}
    assert len(jtis) == 5
    assert "kid" not in json.loads(b64d(tokens[0].split(".")[0]))


def test_default_algorithms_follow_the_key(keys):
    assert PrivateKeyJwt(CLIENT_ID, keys["ES256"][0]).alg == "ES256"
    assert PrivateKeyJwt(CLIENT_ID, keys["RS256"][0]).alg == "RS256"
    assert PrivateKeyJwt(CLIENT_ID, keys["RS256"][0].decode(), alg="PS256").alg == "PS256"


def test_keys_and_algorithms_the_idp_refuses_are_refused_here(keys):
    small = rsa.generate_private_key(public_exponent=65537, key_size=1024)  # noqa: S505 - the refusal under test
    p384 = ec.generate_private_key(ec.SECP384R1())
    for key in (small, p384):
        pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                serialization.NoEncryption())  # fmt: skip
        with pytest.raises(ConfigError) as e:
            PrivateKeyJwt(CLIENT_ID, pem)
        assert e.value.code == "invalid_private_key"
    for pem, alg in ((keys["RS256"][0], "ES256"), (keys["ES256"][0], "RS256"), (keys["RS256"][0], "HS256")):
        with pytest.raises(ConfigError) as e:
            PrivateKeyJwt(CLIENT_ID, pem, alg=alg)
        assert e.value.code == "invalid_algorithm"
    with pytest.raises(ConfigError) as e:
        PrivateKeyJwt(CLIENT_ID, keys["ES256"][0], kid="x" * 256)
    assert e.value.code == "invalid_key_id"


def test_unreadable_pem_error_quotes_nothing():
    junk = "-----BEGIN PRIVATE KEY-----\nc2VjcmV0LWtleS1ieXRlcw==\n-----END PRIVATE KEY-----\n"
    with pytest.raises(ConfigError) as e:
        PrivateKeyJwt(CLIENT_ID, junk)
    assert e.value.code == "invalid_private_key"
    assert "c2VjcmV0" not in str(e.value)


def test_repr_never_shows_the_key(keys):
    pem, _ = keys["ES256"]
    signer = PrivateKeyJwt(CLIENT_ID, pem, kid="k1")
    assert repr(signer) == "PrivateKeyJwt(client_id='svc-project-etl', kid='k1', alg='ES256')"
    connection = resolve(host=HOST, client_id=CLIENT_ID, private_key=pem, env={})
    assert "PRIVATE" not in repr(connection)


@pytest.mark.parametrize("alg", ["ES256", "RS256", "PS256"])
def test_public_jwk_is_public_only_and_fits_the_idp(keys, alg):
    pem, key = keys[alg]
    jwk = PrivateKeyJwt(CLIENT_ID, pem, alg=alg).public_jwk()
    assert not PRIVATE_MEMBERS & set(jwk)  # clients.rs client_key: PRIVATE_JWK_MEMBERS refused
    assert jwk["use"] == "sig" and jwk["alg"] == alg  # assertion.rs decoding_key: alg and use fit
    assert jwk["kid"] == thumbprint(jwk)
    if alg == "ES256":
        assert jwk["kty"] == "EC" and jwk["crv"] == "P-256"
        assert len(b64d(jwk["x"])) == len(b64d(jwk["y"])) == 32
    else:
        assert jwk["kty"] == "RSA" and len(b64d(jwk["n"])) == 256 and jwk["e"] == "AQAB"
    assert public_jwk(key.public_key(), alg=alg) == jwk


def test_thumbprint_matches_rfc_7638_example():
    # RFC 7638 section 3.1.
    jwk = {
        "kty": "RSA",
        "e": "AQAB",
        "n": "0vx7agoebGcQSuuPiLJXZptN9nndrQmbXEps2aiAFbWhM78LhWx4cbbfAAtVT86zwu1RK7aPFFxuhDR1L6tSoc_BJECPebWKRXjBZCiFV4n"
        "3oknjhMstn64tZ_2W-5JsGY4Hc5n9yBXArwl93lqt7_RN5w6Cf0h4QyQ5v-65YGjQR0_FDW2QvzqY368QQMicAtaSqzs8KJZgnYb9c7d0zgdAZHzu6qMQvRL"
        "5hajrn1n91CbOpbISD08qNLyrdkt-bFTWhAI4vMQFh6WeZu0fM4lFd2NcRwr3XPksINHaQ-G_xBniIqbw0Ls1jF44-csFCur-kEgU8awapJzKnqDKgw",
    }
    assert thumbprint(jwk) == "NzbLsXh8uDCcd-6MNwXF4W_7noWXFZAfHkxZsRGC9Xs"


def test_from_file_warns_when_others_may_read_and_refuses_a_missing_file(tmp_path, keys):
    path = tmp_path / "etl.pem"
    path.write_bytes(keys["ES256"][0])
    path.chmod(0o644)
    with pytest.warns(RuntimeWarning, match="chmod 600"):
        PrivateKeyJwt.from_file(CLIENT_ID, path)
    path.chmod(0o600)
    assert PrivateKeyJwt.from_file(CLIENT_ID, path).alg == "ES256"
    with pytest.raises(ConfigError) as e:
        PrivateKeyJwt.from_file(CLIENT_ID, tmp_path / "missing.pem")
    assert e.value.code == "private_key_unreadable"


# --- the token endpoint ------------------------------------------------------------------------------------------


class FakeIdp:
    """``/v1/config``, discovery and a token endpoint that verifies assertions like dp-idp (signature and claims)."""

    def __init__(self, public_key=None):
        self.public_key = public_key
        self.forms: list[dict[str, list[str]]] = []
        self.claims: list[dict] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/api/data/v1/config":
            return httpx.Response(200, json={"api_version": "1", "service_version": "0.3.0", "issuer": ISSUER,
                                             "client_id": "portal-data-cli", "audience": "portal-data",
                                             "polaris_uri": None, "polaris_realm": "portal", "object_store_uri": None,
                                             "object_store_path_style": True, "capabilities": []})  # fmt: skip
        if path == "/t/default/.well-known/openid-configuration":
            return httpx.Response(200, json={"issuer": ISSUER, "token_endpoint": TOKEN_URL,
                                             "authorization_endpoint": f"{ISSUER}/oauth2/authorize"})  # fmt: skip
        if path == "/t/default/oauth2/token":
            form = parse_qs(request.content.decode())
            self.forms.append(form)
            if "client_assertion" in form:
                # client_auth.rs presented(): one method only, the jwt-bearer type
                assert "client_secret" not in form and "authorization" not in request.headers
                assert form["client_assertion_type"] == [CLIENT_ASSERTION_TYPE]
                header, claims = verify(form["client_assertion"][0], self.public_key)
                assert claims["iss"] == claims["sub"] == form["client_id"][0] == CLIENT_ID
                assert claims["aud"] == ISSUER  # client_auth.rs: the issuer alone is not logged
                assert 0 < claims["exp"] - claims["iat"] <= MAX_LIFETIME
                assert claims["jti"] not in {c["jti"] for c in self.claims}  # assertion_jti_use: no replay
                self.claims.append(claims)
            else:
                assert form["client_secret"] == [SECRET] and form["client_id"] == [CLIENT_ID]
            return httpx.Response(200, json={"access_token": ACCESS, "expires_in": 300})
        if path == "/api/data/v1/workspaces":
            assert request.headers["authorization"] == f"Bearer {ACCESS}"
            return httpx.Response(200, json={"items": [], "next_cursor": None})
        return httpx.Response(404)


def test_client_credentials_with_a_key_file_sends_a_fresh_assertion_per_request(tmp_path, keys, caplog):
    pem, key = keys["ES256"]
    path = tmp_path / "etl.pem"
    path.write_bytes(pem)
    path.chmod(0o600)
    idp = FakeIdp(key.public_key())
    env = {"CIDP_CLIENT_ID": CLIENT_ID, "CIDP_CLIENT_KEY_FILE": str(path), "CIDP_CLIENT_KEY_ID": "etl-1"}
    caplog.set_level(logging.DEBUG)
    with CIDPClient(host=HOST, env=env, transport=httpx.MockTransport(idp)) as client:
        assert client.connection.auth == "client_credentials"
        assert isinstance(client.tokens, ClientCredentials) and client.tokens.method == "private_key_jwt"
        list(client.workspaces.list(limit=1))
        client.tokens.refresh()
    assert len(idp.claims) == 2
    assert idp.forms[0]["grant_type"] == ["client_credentials"]
    for form in idp.forms:
        assert json.loads(b64d(form["client_assertion"][0].split(".")[0]))["kid"] == "etl-1"
        assert form["client_assertion"][0] not in caplog.text
    assert "BEGIN" not in caplog.text


def test_token_exchange_with_a_key(keys):
    pem, key = keys["RS256"]
    idp = FakeIdp(key.public_key())
    with CIDPClient(host=HOST, client_id=CLIENT_ID, private_key=pem, upstream_token="eyJ.upstream.sig", env={},
                    transport=httpx.MockTransport(idp)) as client:  # fmt: skip
        assert isinstance(client.tokens, UpstreamTokenExchange)
        client.tokens.token()
    form = idp.forms[0]
    assert form["grant_type"] == [TOKEN_EXCHANGE_GRANT_TYPE]
    assert form["subject_token"] == ["eyJ.upstream.sig"]
    assert len(idp.claims) == 1


def test_a_secret_client_works_unchanged():
    idp = FakeIdp()
    env = {"CIDP_CLIENT_ID": CLIENT_ID, "CIDP_CLIENT_SECRET": SECRET}
    with CIDPClient(host=HOST, env=env, transport=httpx.MockTransport(idp)) as client:
        assert client.tokens.method == "client_secret_post"  # type: ignore[attr-defined]
        list(client.workspaces.list(limit=1))
    assert idp.forms == [{"grant_type": ["client_credentials"], "client_id": [CLIENT_ID], "client_secret": [SECRET]}]


def test_a_signer_for_another_client_is_refused(keys):
    signer = PrivateKeyJwt("someone-else", keys["ES256"][0])
    with pytest.raises(ConfigError) as e:
        ClientCredentials(None, CLIENT_ID, signer, None)  # type: ignore[arg-type]
    assert e.value.code == "client_id_mismatch"


# --- configuration -----------------------------------------------------------------------------------------------


def test_config_reads_the_key_from_profile_or_named_env(tmp_path):
    cfg = tmp_path / "connections.toml"
    cfg.write_text(f'[etl]\nhost = "{HOST}"\nauth = "client_credentials"\nclient_id = "{CLIENT_ID}"\n'
                   'private_key_file = "~/keys/etl.pem"\nkey_id = "etl-1"\n'
                   f'[job]\nhost = "{HOST}"\nauth = "client_credentials"\nclient_id = "{CLIENT_ID}"\n'
                   'private_key_file_env = "JOB_KEY"\n')  # fmt: skip
    cfg.chmod(0o600)
    c = resolve(profile="etl", env={"CIDP_CONFIG_FILE": str(cfg)})
    assert (c.auth, c.private_key_file, c.key_id, c.client_secret) == ("client_credentials", "~/keys/etl.pem",
                                                                      "etl-1", None)  # fmt: skip
    c = resolve(profile="job", env={"CIDP_CONFIG_FILE": str(cfg), "JOB_KEY": "/run/secrets/key.pem"})
    assert c.private_key_file == "/run/secrets/key.pem" and c.uses_private_key


def test_config_secret_and_key_together_is_ambiguous_but_an_argument_wins():
    env = {"CIDP_CLIENT_ID": CLIENT_ID, "CIDP_CLIENT_SECRET": SECRET, "CIDP_CLIENT_KEY_FILE": "/k.pem"}
    with pytest.raises(ConfigError) as e:
        resolve(host=HOST, env=env)
    assert e.value.code == "ambiguous_auth"
    c = resolve(host=HOST, client_secret=SECRET, env={**env, "CIDP_CLIENT_SECRET": ""})
    assert c.client_secret == SECRET and not c.uses_private_key
    c = resolve(host=HOST, private_key_file="/other.pem", env=env)
    assert c.private_key_file == "/other.pem" and c.client_secret is None
    with pytest.raises(ConfigError) as e:
        resolve(host=HOST, client_secret=SECRET, private_key_file="/k.pem", env={})
    assert e.value.code == "ambiguous_auth"


def test_key_settings_are_dropped_for_a_person_sign_in():
    c = resolve(host=HOST, env={"CIDP_CLIENT_KEY_FILE": "/k.pem"})  # no client id: a browser sign-in
    assert c.auth == "browser" and c.private_key_file is None and c.key_id is None


# --- the CLI -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("alg", ["ES256", "RS256"])
def test_cli_keygen_writes_a_private_key_600_and_prints_the_public_jwk(tmp_path, alg):
    out = tmp_path / "etl.pem"
    runner = CliRunner()
    r = runner.invoke(cli.app, ["keygen", str(out), "--alg", alg, "--kid", "etl-1", "--bits", "2048"])
    assert r.exit_code == 0, r.output
    jwk = json.loads(r.stdout)
    assert jwk["kid"] == "etl-1" and jwk["alg"] == alg and not PRIVATE_MEMBERS & set(jwk)
    assert stat.S_IMODE(os.stat(out).st_mode) == 0o600
    signer = PrivateKeyJwt.from_file(CLIENT_ID, out, kid="etl-1")
    assert signer.public_jwk() == jwk
    r2 = runner.invoke(cli.app, ["jwk", str(out), "--kid", "etl-1"])
    assert r2.exit_code == 0 and json.loads(r2.stdout) == jwk
    assert "PRIVATE" not in r.stdout + r2.stdout
    r3 = runner.invoke(cli.app, ["keygen", str(out)])
    assert r3.exit_code != 0 and "key_file_exists" in r3.stderr
