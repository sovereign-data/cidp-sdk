"""Spark Connect session token renewal (IC-3 task 2.2 / Owner Decision D7).

Verifies that ``SparkTokenInterceptor`` and ``CIDPClient.spark_*`` inject fresh ``authorization: Bearer <token>``
metadata on every unary-unary, unary-stream, stream-unary and stream-stream gRPC call, automatically renew across
token expiry past 5 minutes without reconnecting, retry once on ``UNAUTHENTICATED`` via ``TokenSource.refresh()``, and
keep ``pyspark``/``grpc`` optional.
"""

from __future__ import annotations

import builtins
import sys
import types
from dataclasses import dataclass
from typing import Any
from urllib.parse import parse_qs

import httpx
import pytest

from cidp_sdk import CIDPClient, ConfigError, SparkTokenInterceptor
from cidp_sdk._http import TokenSource
from cidp_sdk.auth import SKEW
from cidp_sdk.spark import spark_headers

HOST = "https://portal.example.org"
ISSUER = "https://sso.example.org/realms/portal"
TOK1 = "eyJ.spark-access-token-one.sig"
TOK2 = "eyJ.spark-access-token-two.sig"
TOK3 = "eyJ.spark-access-token-three.sig"
REFRESH = "spark-refresh-token-secret"


@dataclass
class FakeStatusCode:
    name: str


UNAUTHENTICATED = FakeStatusCode("UNAUTHENTICATED")
PERMISSION_DENIED = FakeStatusCode("PERMISSION_DENIED")
OK = FakeStatusCode("OK")


class FakeRpcError(Exception):
    def __init__(self, status: FakeStatusCode, details: str = ""):
        super().__init__(f"{status.name}: {details}")
        self._status = status

    def code(self) -> FakeStatusCode:
        return self._status


class FakeCall:
    """Minimal stand-in for a completed gRPC Call/Future."""

    def __init__(self, value: Any = None, *, status: FakeStatusCode = OK, done: bool = True):
        self.value = value
        self._status = status
        self._done = done

    def done(self) -> bool:
        return self._done

    def code(self) -> FakeStatusCode:
        return self._status


@dataclass
class FakeDetails:
    method: str = "/spark.connect.SparkConnectService/ExecutePlan"
    timeout: float | None = 30.0
    metadata: tuple[tuple[str, str], ...] | None = None
    credentials: Any = None
    wait_for_ready: bool | None = None
    compression: Any = None


class RotatingTokens(TokenSource):
    def __init__(self, tokens: list[str], *, can_refresh: bool = True):
        self._tokens = list(tokens)
        self._index = 0
        self._can_refresh = can_refresh
        self.refresh_calls = 0

    def token(self) -> str:
        return self._tokens[self._index]

    def refresh(self) -> bool:
        self.refresh_calls += 1
        if not self._can_refresh or self._index + 1 >= len(self._tokens):
            return False
        self._index += 1
        return True


def _auth_header(details: Any) -> list[str]:
    return [v for k, v in (details.metadata or ()) if k.lower() == "authorization"]


def test_interceptor_injects_fresh_bearer_and_strips_stale_auth_across_all_rpc_shapes():
    tokens = RotatingTokens([TOK1, TOK2])
    interceptor = SparkTokenInterceptor(
        tokens,
        extra_headers={"X-Portal-Trace": "t-1", "Authorization": "Bearer should-be-ignored"},
    )
    assert TOK1 not in repr(interceptor) and TOK2 not in repr(interceptor)
    assert interceptor.headers() == [("authorization", f"Bearer {TOK1}"), ("x-portal-trace", "t-1")]
    assert spark_headers(tokens, extra_headers={"X-Custom": "v"}) == [
        ("authorization", f"Bearer {TOK1}"),
        ("x-custom", "v"),
    ]

    seen: list[tuple[str, tuple[tuple[str, str], ...]]] = []
    base_details = FakeDetails(
        metadata=(("Authorization", "Bearer stale-token"), ("x-keep", "yes"), ("x-portal-trace", "old"))
    )

    # unary-unary
    res = interceptor.intercept_unary_unary(
        lambda d, req: (seen.append(("uu", d.metadata)), f"ok:{req}")[1],
        base_details,
        "plan-1",
    )
    assert res == "ok:plan-1"

    # unary-stream
    stream = interceptor.intercept_unary_stream(
        lambda d, req: (seen.append(("us", d.metadata)), iter([f"{req}:a", f"{req}:b"]))[1],
        base_details,
        "plan-2",
    )
    assert list(stream) == ["plan-2:a", "plan-2:b"]

    # stream-unary
    res_su = interceptor.intercept_stream_unary(
        lambda d, reqs: (seen.append(("su", d.metadata)), list(reqs))[1],
        base_details,
        iter(["c1", "c2"]),
    )
    assert res_su == ["c1", "c2"]

    # stream-stream
    res_ss = interceptor.intercept_stream_stream(
        lambda d, reqs: (seen.append(("ss", d.metadata)), iter([x.upper() for x in reqs]))[1],
        base_details,
        iter(["m1", "m2"]),
    )
    assert list(res_ss) == ["M1", "M2"]

    for shape, md in seen:
        assert [v for k, v in md if k.lower() == "authorization"] == [f"Bearer {TOK1}"], shape
        assert ("x-keep", "yes") in md
        assert ("x-portal-trace", "t-1") in md
        assert ("x-portal-trace", "old") not in md


def test_interceptor_auto_renews_past_expiry_on_real_cidp_client(memory_keyring):
    """Simulates a Spark Connect session living past 5 minutes on a ``CIDPClient`` with a keyring refresh token."""
    now = [0.0]
    memory_keyring.values[("cidp-sdk", f"{HOST}|default")] = REFRESH
    issued = iter([TOK1, TOK2])
    refresh_grants = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal refresh_grants
        if request.url.path == "/api/data/v1/config":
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
                    "capabilities": [],
                },
            )
        if request.url.path == "/realms/portal/.well-known/openid-configuration":
            return httpx.Response(
                200,
                json={
                    "issuer": ISSUER,
                    "authorization_endpoint": f"{ISSUER}/auth",
                    "token_endpoint": f"{ISSUER}/token",
                },
            )
        if request.url.path == "/realms/portal/token":
            form = parse_qs(request.content.decode())
            assert form["grant_type"] == ["refresh_token"]
            refresh_grants += 1
            return httpx.Response(
                200,
                json={"access_token": next(issued), "refresh_token": REFRESH, "expires_in": 300},
            )
        raise AssertionError(request.url)

    with CIDPClient(
        host=HOST,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(handler),
        opener=lambda _u: (_ for _ in ()).throw(AssertionError("browser must not open")),
        clock=lambda: now[0],
    ) as client:
        interceptor = client.spark_token_interceptor()
        sent: list[list[str]] = []

        # t=0: first Spark Connect call gets TOK1
        interceptor.intercept_unary_stream(
            lambda d, _req: (sent.append(_auth_header(d)), iter(["row-1"]))[1],
            FakeDetails(),
            "q1",
        )
        assert sent[-1] == [f"Bearer {TOK1}"] and refresh_grants == 1

        # t=200 (< 300 - SKEW): reuses cached TOK1
        now[0] = 200.0
        assert client.spark_headers() == [("authorization", f"Bearer {TOK1}")]
        assert refresh_grants == 1

        # t=305 (> 5 minutes): next RPC on the SAME interceptor automatically refreshes and sends TOK2
        now[0] = 300.0 - SKEW + 1.0
        rows = list(
            interceptor.intercept_unary_stream(
                lambda d, _req: (sent.append(_auth_header(d)), iter(["row-2"]))[1],
                FakeDetails(),
                "q2",
            )
        )
        assert rows == ["row-2"]
        assert sent[-1] == [f"Bearer {TOK2}"] and refresh_grants == 2


def test_interceptor_retries_once_on_unauthenticated_unary_unary():
    # Case 1: continuation raises RpcError(UNAUTHENTICATED)
    tokens = RotatingTokens([TOK1, TOK2])
    interceptor = SparkTokenInterceptor(tokens)
    seen: list[list[str]] = []

    def cont_raise(details: Any, req: str) -> str:
        seen.append(_auth_header(details))
        if len(seen) == 1:
            raise FakeRpcError(UNAUTHENTICATED, "expired")
        return f"done:{req}"

    assert interceptor.intercept_unary_unary(cont_raise, FakeDetails(), "cfg") == "done:cfg"
    assert seen == [[f"Bearer {TOK1}"], [f"Bearer {TOK2}"]]
    assert tokens.refresh_calls == 1

    # Case 2: continuation returns a completed Call with code() == UNAUTHENTICATED
    tokens2 = RotatingTokens([TOK1, TOK2])
    interceptor2 = SparkTokenInterceptor(tokens2)
    seen2: list[list[str]] = []

    def cont_call(details: Any, req: str) -> FakeCall:
        seen2.append(_auth_header(details))
        if len(seen2) == 1:
            return FakeCall(status=UNAUTHENTICATED)
        return FakeCall(value=f"ok:{req}", status=OK)

    call = interceptor2.intercept_unary_unary(cont_call, FakeDetails(), "analyze")
    assert call.code() == OK and call.value == "ok:analyze"
    assert seen2 == [[f"Bearer {TOK1}"], [f"Bearer {TOK2}"]]

    # Case 3: retry is capped at once (second UNAUTHENTICATED propagates)
    tokens3 = RotatingTokens([TOK1, TOK2, TOK3])
    interceptor3 = SparkTokenInterceptor(tokens3)
    attempts = 0

    def always_unauth(_details: Any, _req: str) -> str:
        nonlocal attempts
        attempts += 1
        raise FakeRpcError(UNAUTHENTICATED, "still bad")

    with pytest.raises(FakeRpcError):
        interceptor3.intercept_unary_unary(always_unauth, FakeDetails(), "cfg")
    assert attempts == 2 and tokens3.refresh_calls == 1

    # Case 4: non-UNAUTHENTICATED error is NOT retried
    tokens4 = RotatingTokens([TOK1, TOK2])
    interceptor4 = SparkTokenInterceptor(tokens4)
    with pytest.raises(FakeRpcError):
        interceptor4.intercept_unary_unary(
            lambda _d, _r: (_ for _ in ()).throw(FakeRpcError(PERMISSION_DENIED)),
            FakeDetails(),
            "cfg",
        )
    assert tokens4.refresh_calls == 0


def test_interceptor_retries_once_on_unauthenticated_unary_stream():
    # Fails on first next() before yielding any item -> refreshes and succeeds
    tokens = RotatingTokens([TOK1, TOK2])
    interceptor = SparkTokenInterceptor(tokens)
    seen: list[list[str]] = []

    def cont(details: Any, _req: str):
        seen.append(_auth_header(details))
        attempt = len(seen)

        def gen():
            if attempt == 1:
                raise FakeRpcError(UNAUTHENTICATED, "token expired")
            yield "batch-1"
            yield "batch-2"

        return gen()

    result = list(interceptor.intercept_unary_stream(cont, FakeDetails(), "execute"))
    assert result == ["batch-1", "batch-2"]
    assert seen == [[f"Bearer {TOK1}"], [f"Bearer {TOK2}"]]
    assert tokens.refresh_calls == 1

    # Fails AFTER yielding first item -> must NOT retry mid-stream
    tokens2 = RotatingTokens([TOK1, TOK2])
    interceptor2 = SparkTokenInterceptor(tokens2)

    def mid_stream_fail(_details: Any, _req: str):
        def gen():
            yield "first-batch"
            raise FakeRpcError(UNAUTHENTICATED, "mid-stream")

        return gen()

    stream = interceptor2.intercept_unary_stream(mid_stream_fail, FakeDetails(), "execute")
    assert next(stream) == "first-batch"
    with pytest.raises(FakeRpcError):
        next(stream)
    assert tokens2.refresh_calls == 0

    # Non-refreshable token (StaticToken-like) -> propagates without retry
    static_tokens = RotatingTokens([TOK1], can_refresh=False)
    interceptor3 = SparkTokenInterceptor(static_tokens)
    with pytest.raises(FakeRpcError):
        interceptor3.intercept_unary_stream(
            lambda _d, _r: (_ for _ in ()).throw(FakeRpcError(UNAUTHENTICATED)),
            FakeDetails(),
            "execute",
        )
    assert static_tokens.refresh_calls == 1


def test_interceptor_retries_once_on_unauthenticated_stream_unary_and_stream_stream():
    # stream-unary replays request chunks once after refresh
    tokens = RotatingTokens([TOK1, TOK2])
    interceptor = SparkTokenInterceptor(tokens)
    seen_su: list[tuple[list[str], list[str]]] = []

    def cont_su(details: Any, req_iter: Any) -> str:
        items = list(req_iter)
        seen_su.append((_auth_header(details), items))
        if len(seen_su) == 1:
            raise FakeRpcError(UNAUTHENTICATED, "expired")
        return ",".join(items)

    res = interceptor.intercept_stream_unary(cont_su, FakeDetails(), (x for x in ["chunk-1", "chunk-2"]))
    assert res == "chunk-1,chunk-2"
    assert seen_su == [([f"Bearer {TOK1}"], ["chunk-1", "chunk-2"]), ([f"Bearer {TOK2}"], ["chunk-1", "chunk-2"])]

    # stream-stream replays request chunks once when response fails before first item
    tokens2 = RotatingTokens([TOK1, TOK2])
    interceptor2 = SparkTokenInterceptor(tokens2)
    seen_ss: list[tuple[list[str], list[str]]] = []

    def cont_ss(details: Any, req_iter: Any):
        items = list(req_iter)
        seen_ss.append((_auth_header(details), items))
        attempt = len(seen_ss)

        def gen():
            if attempt == 1:
                raise FakeRpcError(UNAUTHENTICATED, "expired")
            for item in items:
                yield f"echo:{item}"

        return gen()

    res_ss = list(interceptor2.intercept_stream_stream(cont_ss, FakeDetails(), (x for x in ["a", "b"])))
    assert res_ss == ["echo:a", "echo:b"]
    assert seen_ss == [([f"Bearer {TOK1}"], ["a", "b"]), ([f"Bearer {TOK2}"], ["a", "b"])]


def test_spark_session_validation_and_channel_builder_integration(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/data/v1/config":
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
                    "capabilities": [],
                },
            )
        if request.url.path == "/api/data/v1/workspaces/sales":
            return httpx.Response(
                200,
                json={
                    "slug": "sales",
                    "display_name": "Sales",
                    "home_catalog": "sales_cat",
                    "default_schema": "default",
                    "status": "ready",
                    "viewer_groups": [],
                    "admin_group": "SG-Admin",
                    "allowed_actions": ["view"],
                    "external_id": None,
                },
            )
        raise AssertionError(request.url)

    monkeypatch.delenv("SPARK_REMOTE", raising=False)
    with CIDPClient(
        host=HOST,
        token=TOK1,
        env={"CIDP_CONFIG_FILE": "/nonexistent"},
        transport=httpx.MockTransport(handler),
    ) as client:
        # No remote configured
        with pytest.raises(ConfigError) as exc:
            client.spark_session()
        assert exc.value.code == "no_spark_remote"

        # Invalid remote scheme
        with pytest.raises(ConfigError) as exc2:
            client.spark_session("https://not-spark.example.org")
        assert exc2.value.code == "invalid_spark_remote"

        # Missing optional pyspark/grpc raises clean ConfigError
        real_import = builtins.__import__

        def block_pyspark(name: str, *args: Any, **kwargs: Any) -> Any:
            if name == "grpc" or name.startswith("pyspark"):
                raise ImportError("not installed")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", block_pyspark)
        with pytest.raises(ConfigError) as exc3:
            client.spark_session("sc://spark-gw:15002")
        assert exc3.value.code == "no_spark"
        monkeypatch.setattr(builtins, "__import__", real_import)

        # Install fake grpc + pyspark modules to verify channel_builder & session wiring end-to-end
        intercepted: list[tuple[Any, Any]] = []
        created_sessions: list[Any] = []

        fake_grpc = types.ModuleType("grpc")
        fake_grpc.intercept_channel = lambda ch, ic: (intercepted.append((ch, ic)), ("wrapped", ch, ic))[1]  # type: ignore[attr-defined]

        class FakeDefaultChannelBuilder:
            def __init__(self, url: str):
                self.url = url

            def metadata(self) -> list[tuple[str, str]]:
                return [("authorization", "Bearer stale-from-url"), ("x-spark-opt", "1")]

            def toChannel(self) -> str:  # noqa: N802
                return f"raw-channel:{self.url}"

        class FakeCatalog:
            def __init__(self):
                self.current_catalog: str | None = None
                self.current_db: str | None = None

            def setCurrentCatalog(self, name: str) -> None:  # noqa: N802
                self.current_catalog = name

            def setCurrentDatabase(self, name: str) -> None:  # noqa: N802
                self.current_db = name

        class FakeSparkSession:
            class _Builder:
                def __init__(self):
                    self._cb: Any = None

                def channelBuilder(self, cb: Any) -> Any:  # noqa: N802
                    self._cb = cb
                    return self

                def getOrCreate(self) -> Any:  # noqa: N802
                    s = FakeSparkSession(self._cb)
                    created_sessions.append(s)
                    return s

            builder = _Builder()

            def __init__(self, cb: Any):
                self.cb = cb
                self.catalog = FakeCatalog()

        pyspark_mod = types.ModuleType("pyspark")
        sql_mod = types.ModuleType("pyspark.sql")
        connect_mod = types.ModuleType("pyspark.sql.connect")
        client_mod = types.ModuleType("pyspark.sql.connect.client")
        session_mod = types.ModuleType("pyspark.sql.connect.session")
        client_mod.DefaultChannelBuilder = FakeDefaultChannelBuilder  # type: ignore[attr-defined]
        session_mod.SparkSession = FakeSparkSession  # type: ignore[attr-defined]

        for mod_name, mod in (
            ("grpc", fake_grpc),
            ("pyspark", pyspark_mod),
            ("pyspark.sql", sql_mod),
            ("pyspark.sql.connect", connect_mod),
            ("pyspark.sql.connect.client", client_mod),
            ("pyspark.sql.connect.session", session_mod),
        ):
            monkeypatch.setitem(sys.modules, mod_name, mod)

        sess = client.workspace("sales").spark_session(
            "sc://spark-gw:15002/;token=leaked-url-token",
            schema="tpch",
            extra_headers={"x-cidp-run": "r-1"},
        )
        assert sess.catalog.current_catalog == "sales_cat"
        assert sess.catalog.current_db == "tpch"
        assert "leaked-url-token" not in repr(sess.cb)
        assert TOK1 not in repr(sess.cb)
        # ChannelBuilder.metadata() replaces stale authorization with fresh bearer token
        assert sess.cb.metadata() == [
            ("x-spark-opt", "1"),
            ("authorization", f"Bearer {TOK1}"),
            ("x-cidp-run", "r-1"),
        ]
        # toChannel() wraps channel with SparkTokenInterceptor
        wrapped = sess.cb.toChannel()
        assert wrapped[0] == "wrapped" and isinstance(wrapped[2], SparkTokenInterceptor)
        assert len(intercepted) == 1
