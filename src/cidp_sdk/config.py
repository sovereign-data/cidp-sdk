"""Where the SDK connects and how it signs in (design A5): arguments, then the environment, then a profile.

Profiles live in ``~/.cidp/connections.toml`` (``CIDP_CONFIG_FILE``), as Snowflake keeps its connections::

    default_connection_name = "prod"

    [prod]
    host = "https://portal.example.org"
    auth = "browser"            # or "client_credentials", "token_env"
    workspace = "sales"

A profile never holds a secret: a ``token``, ``secret`` or ``password`` key is refused, as is a file that others may
read. Tokens come from ``CIDP_TOKEN``, client secrets from ``CIDP_CLIENT_SECRET``, refresh tokens from the OS
keyring. A ``private_key_jwt`` client names the path of its PEM private key (``private_key_file``, or
``CIDP_CLIENT_KEY_FILE``), never the key, and optionally its ``key_id`` (``CIDP_CLIENT_KEY_ID``).
"""

from __future__ import annotations

import os
import stat
import tomllib
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from cidp_sdk.errors import ConfigError

Auth = Literal["token", "client_credentials", "browser", "device", "token_exchange"]
AUTHS = ("browser", "device", "client_credentials", "token_exchange", "token_env")
SECRET_WORDS = ("token", "secret", "password")
FILE = Path("~/.cidp/connections.toml")


@dataclass(frozen=True)
class Connection:
    """What a client connects with. ``token`` and ``client_secret`` come from arguments or the environment only."""

    host: str
    auth: Auth
    profile: str | None = None
    workspace: str | None = None
    polaris_uri: str | None = None
    client_id: str | None = None
    upstream_idp: str | None = None
    token: str | None = field(default=None, repr=False)
    client_secret: str | None = field(default=None, repr=False)
    upstream_token: str | None = field(default=None, repr=False)
    # private_key_jwt: the PEM key itself (an argument only) or the path of a PEM file, and the registered kid.
    private_key: bytes | None = field(default=None, repr=False)
    private_key_file: str | None = None
    key_id: str | None = None

    @property
    def uses_private_key(self) -> bool:
        return self.private_key is not None or self.private_key_file is not None


def config_file(env: Mapping[str, str]) -> Path:
    return Path(env.get("CIDP_CONFIG_FILE") or FILE).expanduser()


def load_profiles(path: Path) -> dict[str, Any]:
    """The file's tables; refused when group or others may read or write it (``chmod 600``)."""
    if not path.exists():
        return {}
    if os.name == "posix" and stat.S_IMODE(path.stat().st_mode) & 0o077:
        raise ConfigError(f"{path} may be read by others: run `chmod 600 {path}`", code="config_file_mode")
    try:
        return tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as e:
        raise ConfigError(f"{path} is not valid TOML: {e}", code="config_file_invalid") from None


def _profile(data: dict[str, Any], name: str, path: Path, explicit: bool) -> dict[str, Any]:
    section = data.get(name)
    if section is None:
        if explicit:
            raise ConfigError(f"No profile [{name}] in {path}", code="profile_missing")
        return {}
    if not isinstance(section, dict):
        raise ConfigError(f"[{name}] in {path} is not a table", code="config_file_invalid")
    leaked = sorted(
        k for k in section if any(w in k.lower() for w in SECRET_WORDS) and k not in ("token_env", "upstream_token_env")
    )
    if leaked:
        raise ConfigError(
            f"Profile [{name}] in {path} holds {', '.join(leaked)}: secrets do not go in this file. Remove it; set "
            'CIDP_TOKEN or CIDP_CLIENT_SECRET in the environment, or sign in with auth = "browser"',
            code="secret_in_profile",
        )
    allowed_keys = {
        "host",
        "auth",
        "workspace",
        "polaris_uri",
        "client_id",
        "token_env",
        "upstream_token_env",
        "upstream_idp",
        "private_key_file",
        "private_key_file_env",
        "key_id",
    }
    unknown = sorted(set(section) - allowed_keys)
    if unknown:
        keys = ", ".join(unknown)
        raise ConfigError(f"Profile [{name}] in {path} has unknown keys: {keys}", code="config_file_invalid")
    if section.get("auth", "browser") not in AUTHS:
        raise ConfigError(f"Profile [{name}]: auth is one of {', '.join(AUTHS)}", code="config_file_invalid")
    return section


def resolve(*, profile: str | None = None, host: str | None = None, token: str | None = None,
            client_id: str | None = None, client_secret: str | None = None, workspace: str | None = None,
            device: bool = False, upstream_token: str | Callable[[], str] | None = None,
            upstream_idp: str | None = None, private_key: bytes | str | None = None,
            private_key_file: str | os.PathLike[str] | None = None, key_id: str | None = None,
            env: Mapping[str, str] | None = None) -> Connection:  # fmt: skip
    """The connection: each value from the arguments, else the environment, else the profile.

    A confidential client authenticates with a secret or a private key (``private_key_jwt``), never both: a kind given
    as an argument wins over the other kind from the environment or profile; both from there is ``ambiguous_auth``.
    """
    if private_key is not None and private_key_file is not None:
        raise ConfigError("Pass only one of private_key or private_key_file", code="ambiguous_auth")
    if upstream_token is not None and (token is not None or device):
        raise ConfigError("Pass only one of token, device or upstream_token", code="ambiguous_auth")
    env = os.environ if env is None else env
    path = config_file(env)
    explicit = profile or env.get("CIDP_PROFILE")
    data = load_profiles(path) if (path.exists() or explicit) else {}
    if explicit and not path.exists():
        raise ConfigError(f"Profile {explicit!r} asked for, but {path} does not exist", code="profile_missing")
    name = explicit or str(data.get("default_connection_name") or "default")
    section = _profile(data, name, path, bool(explicit) or "default_connection_name" in data)
    used = name if section else None

    host = host or env.get("CIDP_HOST") or section.get("host")
    if not host:
        raise ConfigError("No host: pass host=, set CIDP_HOST, or add a profile to " + str(path), code="no_host")
    if not host.startswith(("https://", "http://")):
        raise ConfigError(f"host must be an http(s) URL, not {host!r}", code="invalid_host")
    client_id = client_id or env.get("CIDP_CLIENT_ID") or section.get("client_id")
    key_bytes = private_key.encode() if isinstance(private_key, str) else private_key
    key_file: str | None = str(private_key_file) if private_key_file is not None else None
    if client_secret and (key_bytes is not None or key_file):
        raise ConfigError("Pass only one of client_secret or a private key", code="ambiguous_auth")
    if client_secret:
        pass  # the argument's kind wins: no key from the environment or the profile
    elif key_bytes is not None or key_file:
        client_secret = None
    else:
        client_secret = env.get("CIDP_CLIENT_SECRET") or None
        key_file = env.get(section.get("private_key_file_env") or "CIDP_CLIENT_KEY_FILE") or None
        key_file = key_file or section.get("private_key_file")
        if client_secret and key_file:
            raise ConfigError("Both a client secret (CIDP_CLIENT_SECRET) and a private key file are set: keep one",
                              code="ambiguous_auth")  # fmt: skip
    key_id = key_id or env.get("CIDP_CLIENT_KEY_ID") or section.get("key_id")
    credential = bool(client_secret or key_bytes is not None or key_file)
    kind = section.get("auth")

    auth: Auth
    resolved_token: str | None = None
    resolved_upstream_token: str | None = None
    upstream_env_name = section.get("upstream_token_env") or "CIDP_UPSTREAM_TOKEN"
    env_upstream_token = env.get(upstream_env_name) or None
    resolved_upstream_idp = upstream_idp or env.get("CIDP_UPSTREAM_IDP") or section.get("upstream_idp")
    if upstream_token is not None:
        if not (client_id and credential):
            raise ConfigError("upstream_token exchange needs a client id and CIDP_CLIENT_SECRET or a private key "
                              "(CIDP_CLIENT_KEY_FILE)", code="no_client_secret")  # fmt: skip
        auth = "token_exchange"
        if isinstance(upstream_token, str):
            resolved_upstream_token = upstream_token
    else:
        # The environment wins over the profile: a token there is used whatever the profile's auth says.
        resolved_token = token or env.get(section.get("token_env") or "CIDP_TOKEN") or None
        if resolved_token:
            auth = "token"
        elif kind == "token_exchange" or (kind is None and env_upstream_token and not device):
            if not env_upstream_token:
                raise ConfigError(
                    f"Profile [{name}] reads its upstream token from {upstream_env_name}, which is not set",
                    code="no_upstream_token",
                )
            if not (client_id and credential):
                raise ConfigError(
                    "token_exchange needs a client id and CIDP_CLIENT_SECRET or a private key (CIDP_CLIENT_KEY_FILE)",
                    code="no_client_secret",
                )
            auth = "token_exchange"
            resolved_upstream_token = env_upstream_token
        elif kind == "client_credentials" or (kind is None and client_id and credential and not device):
            if not (client_id and credential):
                raise ConfigError("client_credentials needs a client id and CIDP_CLIENT_SECRET or a private key "
                                  "(CIDP_CLIENT_KEY_FILE)", code="no_client_secret")  # fmt: skip
            auth = "client_credentials"
        elif kind == "token_env":
            raise ConfigError(f"Profile [{name}] reads its token from {section.get('token_env') or 'CIDP_TOKEN'}, "
                              "which is not set", code="no_token")  # fmt: skip
        elif device or kind == "device":
            auth = "device"
        else:
            auth = "browser"
    confidential = auth in ("client_credentials", "token_exchange")
    return Connection(
        host=host.rstrip("/"),
        auth=auth,
        profile=used,
        workspace=workspace or env.get("CIDP_WORKSPACE") or section.get("workspace"),
        polaris_uri=section.get("polaris_uri"),
        client_id=client_id,
        upstream_idp=resolved_upstream_idp if auth == "token_exchange" else None,
        token=resolved_token,
        client_secret=client_secret if confidential else None,
        upstream_token=resolved_upstream_token if auth == "token_exchange" else None,
        private_key=key_bytes if confidential else None,
        private_key_file=key_file if confidential else None,
        key_id=key_id if confidential and (key_bytes is not None or key_file) else None,
    )
