"""RFC 8628 Device Authorization Grant, RFC 8693 Upstream JWT Token Exchange, and ``cidp login --device``."""

from __future__ import annotations

import json
import logging
from urllib.parse import parse_qs

import httpx
import pytest
from typer.testing import CliRunner

from cidp_sdk import CIDPClient, ConfigError, DeviceLogin, DevicePrompt, Unauthenticated, UpstreamTokenExchange, cli
from cidp_sdk.auth import DEVICE_GRANT_TYPE, DEVICE_SCOPE, JWT_TOKEN_TYPE, SKEW, TOKEN_EXCHANGE_GRANT_TYPE
from cidp_sdk.config import resolve

HOST = "https://portal.example.org"
ISSUER = "https://sso.example.org/realms/portal"
ACCESS1 = "eyJ.cidp-access-token-one.sig"
ACCESS2 = "eyJ.cidp-access-token-two.sig"
REFRESH1 = "cidp-refresh-token-one-secret"
REFRESH2 = "cidp-refresh-token-two-secret"
DEVICE_CODE = "device-code-secret-value-9999"
USER_CODE = "ABCD-EFGH"
UPSTREAM_JWT1 = "eyJ.upstream-keycloak-jwt-one.sig"
UPSTREAM_JWT2 = "eyJ.upstream-keycloak-jwt-two.sig"
CLIENT_SECRET = "confidential-client-secret-value"


class FakeAuthServer:
    """Fake ``/v1/config``, OIDC discovery, device authorization, token endpoint, and ``/v1/workspaces``."""

    def __init__(
        self,
        *,
        advertise_device: bool = True,
        device_complete_uri: bool = True,
        device_poll_responses: list[tuple[int, dict]] | None = None,
        device_interval: int = 5,
        device_expires_in: int = 600,
        token_expires_in: int = 300,
    ):
        self.advertise_device = advertise_device
        self.device_complete_uri = device_complete_uri
        self.device_poll_responses = list(
            device_poll_responses
            if device_poll_responses is not None
            else [
                (400, {"error": "authorization_pending"}),
                (200, {"access_token": ACCESS1, "refresh_token": REFRESH1, "expires_in": token_expires_in}),
            ]
        )
        self.device_interval = device_interval
        self.device_expires_in = device_expires_in
        self.token_expires_in = token_expires_in
        self.device_requests: list[dict[str, list[str]]] = []
        self.token_requests: list[dict[str, list[str]]] = []
        self.authorization_headers: list[str] = []
        self.workspace_401_once = False
        self.exchange_count = 0

    def __call__(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/api/data/v1/config":
            return httpx.Response(
                200,
                json={
                    "api_version": "1",
                    "service_version": "0.3.0",
                    "issuer": ISSUER,
                    "client_id": "portal-data-cli",
                    "audience": "portal-data",
                    "polaris_uri": None,
                    "polaris_realm": "portal",
                    "object_store_uri": None,
                    "object_store_path_style": True,
                    "capabilities": ["workspaces"],
                },
            )
        if path == "/realms/portal/.well-known/openid-configuration":
            doc = {
                "issuer": ISSUER,
                "authorization_endpoint": f"{ISSUER}/protocol/openid-connect/auth",
                "token_endpoint": f"{ISSUER}/protocol/openid-connect/token",
            }
            if self.advertise_device:
                doc["device_authorization_endpoint"] = f"{ISSUER}/protocol/openid-connect/auth/device"
            return httpx.Response(200, json=doc)
        if path == "/realms/portal/protocol/openid-connect/auth/device":
            form = parse_qs(request.content.decode())
            self.device_requests.append(form)
            payload: dict[str, object] = {
                "device_code": DEVICE_CODE,
                "user_code": USER_CODE,
                "verification_uri": f"{ISSUER}/device",
                "expires_in": self.device_expires_in,
                "interval": self.device_interval,
            }
            if self.device_complete_uri:
                payload["verification_uri_complete"] = f"{ISSUER}/device?user_code={USER_CODE}"
            return httpx.Response(200, json=payload)
        if path == "/realms/portal/protocol/openid-connect/token":
            form = parse_qs(request.content.decode())
            self.token_requests.append(form)
            grant = form["grant_type"][0]
            if grant == DEVICE_GRANT_TYPE:
                assert form["device_code"] == [DEVICE_CODE]
                assert form["client_id"] == ["portal-data-cli"]
                status, body = self.device_poll_responses.pop(0)
                return httpx.Response(status, json=body)
            if grant == "refresh_token":
                if form["refresh_token"] == [REFRESH1]:
                    return httpx.Response(
                        200,
                        json={
                            "access_token": ACCESS2,
                            "refresh_token": REFRESH2,
                            "expires_in": self.token_expires_in,
                        },
                    )
                return httpx.Response(
                    400,
                    json={"error": "invalid_grant", "error_description": f"bad {form['refresh_token'][0]}"},
                )
            if grant == TOKEN_EXCHANGE_GRANT_TYPE:
                assert form["client_secret"] == [CLIENT_SECRET]
                assert form["subject_token_type"] == [JWT_TOKEN_TYPE]
                self.exchange_count += 1
                token = ACCESS1 if self.exchange_count == 1 else ACCESS2
                return httpx.Response(200, json={"access_token": token, "expires_in": self.token_expires_in})
            return httpx.Response(400, json={"error": "unsupported_grant_type"})
        if path == "/api/data/v1/workspaces":
            self.authorization_headers.append(request.headers["authorization"])
            if self.workspace_401_once:
                self.workspace_401_once = False
                return httpx.Response(
                    401,
                    json={"code": "unauthenticated", "message": "expired", "details": {}},
                )
            return httpx.Response(200, json={"items": [], "next_cursor": None})
        return httpx.Response(404, json={"code": "not_found", "message": "Not found", "details": {}})


def test_device_login_happy_path_keyring_and_auto_refresh(memory_keyring, caplog):
    caplog.set_level(logging.DEBUG)
    now = [1000.0]
    slept: list[float] = []
    prompts: list[DevicePrompt] = []

    def fake_sleep(seconds: float) -> None:
        slept.append(seconds)
        now[0] += seconds

    server = FakeAuthServer()
    transport = httpx.MockTransport(server)

    with CIDPClient(
        host=HOST,
        device=True,
        device_notify=prompts.append,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=transport,
        clock=lambda: now[0],
        sleep=fake_sleep,
    ) as client:
        assert isinstance(client.tokens, DeviceLogin)
        assert list(client.workspaces.list()) == []

        # Device request carried client_id and RFC 8628 scope
        assert server.device_requests == [{"client_id": ["portal-data-cli"], "scope": [DEVICE_SCOPE]}]
        assert len(prompts) == 1
        assert prompts[0].verification_uri == f"{ISSUER}/device"
        assert prompts[0].user_code == USER_CODE
        assert prompts[0].verification_uri_complete == f"{ISSUER}/device?user_code={USER_CODE}"
        assert DEVICE_CODE not in repr(prompts[0])
        assert slept == [5.0, 5.0]
        assert server.authorization_headers == [f"Bearer {ACCESS1}"]
        # Refresh token saved in the same keyring slot as BrowserLogin
        assert memory_keyring.values == {("cidp-sdk", f"{HOST}|default"): REFRESH1}

        # Still valid before expiry - SKEW: no extra token call
        now[0] += 200.0
        list(client.workspaces.list())
        assert server.authorization_headers[-1] == f"Bearer {ACCESS1}"
        assert len(server.token_requests) == 2

        # Past expiry - SKEW (> 5 min): auto-refreshes via refresh_token grant without re-prompting
        now[0] += 100.0
        list(client.workspaces.list())
        assert server.token_requests[-1]["grant_type"] == ["refresh_token"]
        assert server.authorization_headers[-1] == f"Bearer {ACCESS2}"
        assert memory_keyring.values == {("cidp-sdk", f"{HOST}|default"): REFRESH2}
        assert len(prompts) == 1

        # No secret leaks in repr or logs
        for shown in (repr(client), repr(client.tokens), repr(client.connection), repr(client._http)):
            assert ACCESS1 not in shown and ACCESS2 not in shown
            assert REFRESH1 not in shown and REFRESH2 not in shown and DEVICE_CODE not in shown
        logging.getLogger("cidp_sdk").warning("leak check %s %s %s", ACCESS1, REFRESH1, DEVICE_CODE)

    # A subsequent default (browser) client reuses the same keyring entry without opening a browser
    def no_browser(_url: str) -> bool:
        raise AssertionError("browser must not open when device refresh token is in keyring")

    memory_keyring.values[("cidp-sdk", f"{HOST}|default")] = REFRESH1
    with CIDPClient(
        host=HOST,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=transport,
        opener=no_browser,
        clock=lambda: now[0],
    ) as client2:
        list(client2.workspaces.list())
        assert server.authorization_headers[-1] == f"Bearer {ACCESS2}"
        client2.logout()
    assert memory_keyring.values == {}

    logged = caplog.text + json.dumps([r.getMessage() for r in caplog.records])
    for secret in (ACCESS1, ACCESS2, REFRESH1, REFRESH2, DEVICE_CODE):
        assert secret not in logged


def test_device_login_slow_down_adds_five_seconds():
    now = [0.0]
    slept: list[float] = []

    def fake_sleep(seconds: float) -> None:
        slept.append(seconds)
        now[0] += seconds

    server = FakeAuthServer(
        device_interval=5,
        device_poll_responses=[
            (400, {"error": "slow_down"}),
            (400, {"error": "authorization_pending"}),
            (400, {"error": "slow_down"}),
            (200, {"access_token": ACCESS1, "refresh_token": REFRESH1, "expires_in": 300}),
        ],
    )
    with CIDPClient(
        host=HOST,
        device=True,
        device_notify=lambda _p: None,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(server),
        clock=lambda: now[0],
        sleep=fake_sleep,
    ) as client:
        assert client.tokens.token() == ACCESS1
    assert slept == [5.0, 10.0, 10.0, 15.0]


@pytest.mark.parametrize(
    ("error_code", "expected_code"),
    [
        ("expired_token", "expired_token"),
        ("access_denied", "access_denied"),
    ],
)
def test_device_login_terminal_errors(error_code: str, expected_code: str):
    server = FakeAuthServer(
        device_poll_responses=[
            (400, {"error": error_code, "error_description": f"echo {DEVICE_CODE}"}),
        ]
    )
    with CIDPClient(
        host=HOST,
        device=True,
        device_notify=lambda _p: None,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(server),
        sleep=lambda _s: None,
    ) as client:
        with pytest.raises(Unauthenticated) as exc:
            client.tokens.token()
        assert exc.value.code == expected_code
        assert DEVICE_CODE not in exc.value.message


def test_device_login_local_deadline_expires():
    now = [0.0]

    def fake_sleep(seconds: float) -> None:
        now[0] += seconds

    server = FakeAuthServer(
        device_interval=5,
        device_expires_in=10,
        device_poll_responses=[
            (400, {"error": "authorization_pending"}),
            (400, {"error": "authorization_pending"}),
        ],
    )
    with CIDPClient(
        host=HOST,
        device=True,
        device_notify=lambda _p: None,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(server),
        clock=lambda: now[0],
        sleep=fake_sleep,
    ) as client:
        with pytest.raises(Unauthenticated) as exc:
            client.tokens.token()
        assert exc.value.code == "expired_token"


def test_device_login_missing_discovery_endpoint():
    server = FakeAuthServer(advertise_device=False)
    with CIDPClient(
        host=HOST,
        device=True,
        device_notify=lambda _p: None,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(server),
        sleep=lambda _s: None,
    ) as client:
        with pytest.raises(ConfigError) as exc:
            client.tokens.token()
        assert exc.value.code == "no_device_endpoint"


def test_device_profile_resolution(tmp_path):
    cfg = tmp_path / "connections.toml"
    cfg.write_text(f'[ssh]\nhost = "{HOST}"\nauth = "device"\n')
    cfg.chmod(0o600)
    conn = resolve(profile="ssh", env={"CIDP_CONFIG_FILE": str(cfg)})
    assert conn.auth == "device" and conn.host == HOST


def test_upstream_token_exchange_cache_refresh_and_no_leak(caplog):
    caplog.set_level(logging.DEBUG)
    now = [500.0]
    upstream_tokens = iter([UPSTREAM_JWT1, UPSTREAM_JWT2])
    server = FakeAuthServer(token_expires_in=300)

    with CIDPClient(
        host=HOST,
        client_id="svc-exchange-client",
        client_secret=CLIENT_SECRET,
        upstream_token=lambda: next(upstream_tokens),
        audience="portal-data",
        upstream_idp="keycloak",
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(server),
        clock=lambda: now[0],
    ) as client:
        assert isinstance(client.tokens, UpstreamTokenExchange)
        assert client.connection.auth == "token_exchange"

        # First call exchanges UPSTREAM_JWT1 -> ACCESS1
        list(client.workspaces.list())
        assert server.authorization_headers == [f"Bearer {ACCESS1}"]
        assert len(server.token_requests) == 1
        assert server.token_requests[0] == {
            "grant_type": [TOKEN_EXCHANGE_GRANT_TYPE],
            "client_id": ["svc-exchange-client"],
            "client_secret": [CLIENT_SECRET],
            "subject_token": [UPSTREAM_JWT1],
            "subject_token_type": [JWT_TOKEN_TYPE],
            "audience": ["portal-data"],
            "upstream_idp": ["keycloak"],
        }

        # Cached before expires_in - SKEW
        now[0] += 300.0 - SKEW - 1.0
        list(client.workspaces.list())
        assert len(server.token_requests) == 1
        assert server.authorization_headers[-1] == f"Bearer {ACCESS1}"

        # Expired past expires_in - SKEW -> calls upstream callback again and exchanges UPSTREAM_JWT2 -> ACCESS2
        now[0] += 2.0
        list(client.workspaces.list())
        assert len(server.token_requests) == 2
        assert server.token_requests[1]["subject_token"] == [UPSTREAM_JWT2]
        assert server.authorization_headers[-1] == f"Bearer {ACCESS2}"

        # No secrets in repr or logs
        for shown in (repr(client), repr(client.tokens), repr(client.connection), repr(client._http)):
            for secret in (UPSTREAM_JWT1, UPSTREAM_JWT2, CLIENT_SECRET, ACCESS1, ACCESS2):
                assert secret not in shown
        logging.getLogger("cidp_sdk").warning("upstream=%s secret=%s cidp=%s", UPSTREAM_JWT1, CLIENT_SECRET, ACCESS1)

    logged = caplog.text + json.dumps([r.getMessage() for r in caplog.records])
    for secret in (UPSTREAM_JWT1, UPSTREAM_JWT2, CLIENT_SECRET, ACCESS1, ACCESS2):
        assert secret not in logged


def test_upstream_token_exchange_string_and_401_retry():
    server = FakeAuthServer(token_expires_in=300)
    server.workspace_401_once = True

    with CIDPClient(
        host=HOST,
        client_id="svc-exchange-client",
        client_secret=CLIENT_SECRET,
        upstream_token=UPSTREAM_JWT1,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(server),
    ) as client:
        list(client.workspaces.list())
        # First call used ACCESS1 -> 401 -> refresh() exchanged again -> ACCESS2
        assert server.authorization_headers == [f"Bearer {ACCESS1}", f"Bearer {ACCESS2}"]
        # Optional audience and upstream_idp omitted when not passed
        assert "audience" not in server.token_requests[0]
        assert "upstream_idp" not in server.token_requests[0]


def test_upstream_token_exchange_validation_errors():
    server = FakeAuthServer()
    # Missing client_secret
    with pytest.raises(ConfigError) as exc:
        CIDPClient(
            host=HOST,
            client_id="svc-exchange-client",
            upstream_token=UPSTREAM_JWT1,
            env={"CIDP_CONFIG_FILE": "/nonexistent"},
            transport=httpx.MockTransport(server),
        )
    assert exc.value.code == "no_client_secret"

    # Ambiguous token + upstream_token
    with pytest.raises(ConfigError) as exc:
        CIDPClient(
            host=HOST,
            token=ACCESS1,
            client_id="svc-exchange-client",
            client_secret=CLIENT_SECRET,
            upstream_token=UPSTREAM_JWT1,
            env={"CIDP_CONFIG_FILE": "/nonexistent"},
            transport=httpx.MockTransport(server),
        )
    assert exc.value.code == "ambiguous_auth"

    # Platform service account refused
    with pytest.raises(ConfigError) as exc:
        CIDPClient(
            host=HOST,
            client_id="portal-data-svc",
            client_secret=CLIENT_SECRET,
            upstream_token=UPSTREAM_JWT1,
            env={"CIDP_CONFIG_FILE": "/nonexistent"},
            transport=httpx.MockTransport(server),
        )
    assert exc.value.code == "service_account"

    # Empty upstream token from callback
    with CIDPClient(
        host=HOST,
        client_id="svc-exchange-client",
        client_secret=CLIENT_SECRET,
        upstream_token=lambda: "   ",
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(server),
    ) as client:
        with pytest.raises(Unauthenticated) as uexc:
            client.tokens.token()
        assert uexc.value.code == "no_upstream_token"


def test_cli_login_device_happy_path_and_keyring_reuse(memory_keyring, monkeypatch):
    server = FakeAuthServer()
    transport = httpx.MockTransport(server)
    env = {"CIDP_HOST": HOST, "CIDP_CONFIG_FILE": "/nonexistent"}

    def make_client(state: cli.State) -> CIDPClient:
        cli.signs_in(
            cli.config.resolve(
                profile=state.profile,
                host=state.host,
                workspace=state.workspace,
                device=state.device,
                env=env,
            )
        )
        return CIDPClient(
            state.profile,
            host=state.host,
            workspace=state.workspace,
            device=state.device,
            device_notify=cli._device_prompt,
            env=env,
            transport=transport,
            opener=lambda _url: (_ for _ in ()).throw(AssertionError("browser must not open")),
            sleep=lambda _s: None,
        )

    monkeypatch.setattr(cli, "make_client", make_client)
    runner = CliRunner()

    r = runner.invoke(cli.app, ["login", "--device"])
    assert r.exit_code == 0, r.output
    assert f"{ISSUER}/device?user_code={USER_CODE}" in r.stderr
    assert USER_CODE in r.stderr
    assert "Signed in to https://portal.example.org (device)." in r.stderr
    assert memory_keyring.values == {("cidp-sdk", f"{HOST}|default"): REFRESH1}
    # Never prints any token or device code
    for secret in (ACCESS1, REFRESH1, DEVICE_CODE):
        assert secret not in r.output

    # Subsequent CLI command (without --device) auto-refreshes from the keyring without opening a browser
    r2 = runner.invoke(cli.app, ["workspaces", "list"])
    assert r2.exit_code == 0, r2.output
    assert server.authorization_headers[-1] == f"Bearer {ACCESS2}"

    # Logout clears the device sign-in's refresh token
    r3 = runner.invoke(cli.app, ["logout"])
    assert r3.exit_code == 0 and memory_keyring.values == {}


def test_cli_login_device_without_complete_uri_and_errors(monkeypatch):
    env = {"CIDP_HOST": HOST, "CIDP_CONFIG_FILE": "/nonexistent"}
    runner = CliRunner()

    # Without verification_uri_complete, prints verification_uri + user_code
    server = FakeAuthServer(device_complete_uri=False)
    monkeypatch.setattr(
        cli,
        "make_client",
        lambda state: CIDPClient(
            host=HOST,
            device=state.device,
            device_notify=cli._device_prompt,
            env=env,
            transport=httpx.MockTransport(server),
            sleep=lambda _s: None,
        ),
    )
    r = runner.invoke(cli.app, ["login", "--device"])
    assert r.exit_code == 0, r.output
    assert f"Go to {ISSUER}/device and enter code: {USER_CODE}" in r.stderr

    # Missing device_authorization_endpoint -> exit 3 (ConfigError)
    no_dev = FakeAuthServer(advertise_device=False)
    monkeypatch.setattr(
        cli,
        "make_client",
        lambda state: CIDPClient(
            host=HOST,
            device=state.device,
            device_notify=cli._device_prompt,
            env=env,
            transport=httpx.MockTransport(no_dev),
            sleep=lambda _s: None,
        ),
    )
    r_no = runner.invoke(cli.app, ["login", "--device"])
    assert r_no.exit_code == 3 and "no_device_endpoint:" in r_no.stderr

    # Denied -> exit 4 (Unauthenticated)
    denied = FakeAuthServer(device_poll_responses=[(400, {"error": "access_denied"})])
    monkeypatch.setattr(
        cli,
        "make_client",
        lambda state: CIDPClient(
            host=HOST,
            device=state.device,
            device_notify=cli._device_prompt,
            env=env,
            transport=httpx.MockTransport(denied),
            sleep=lambda _s: None,
        ),
    )
    r_denied = runner.invoke(cli.app, ["login", "--device"])
    assert r_denied.exit_code == 4 and "access_denied:" in r_denied.stderr

    # client_credentials with --device -> exit 3 (ConfigError)
    monkeypatch.setattr(
        cli,
        "make_client",
        lambda _state: CIDPClient(
            host=HOST,
            client_id="svc-etl",
            client_secret=CLIENT_SECRET,
            env=env,
            transport=httpx.MockTransport(server),
        ),
    )
    r_cc = runner.invoke(cli.app, ["login", "--device"])
    assert r_cc.exit_code == 3 and "device_not_for_client_credentials:" in r_cc.stderr


def test_cli3_bare_token_still_refused_with_login_device(monkeypatch):
    for key in ("CIDP_PROFILE", "CIDP_CLIENT_ID", "CIDP_CLIENT_SECRET", "CIDP_WORKSPACE"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("CIDP_HOST", "http://127.0.0.1:9")
    monkeypatch.setenv("CIDP_CONFIG_FILE", "/nonexistent")
    monkeypatch.setenv("CIDP_TOKEN", ACCESS1)
    r = CliRunner().invoke(cli.app, ["login", "--device"])
    assert r.exit_code == 3 and r.stderr.startswith("token_not_for_cli:") and ACCESS1 not in r.output
