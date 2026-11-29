"""data-api-consistency AC-17 (ai-portal-data, C21): ``client.sql_endpoint()`` names SQE's published Trino and
Flight SQL addresses from ``/v1/config``, with how to sign in as the person and never a token; a deployment that
publishes none, or an unknown protocol, is a ``ConfigError``."""

from __future__ import annotations

import httpx
import pytest

from cidp_sdk import CIDPClient
from cidp_sdk.errors import ConfigError

HOST = "https://portal.example.org"
ISSUER = "https://sso.example.org/realms/portal"
AUTH = {"type": "oauth2", "issuer": ISSUER, "client_id": "portal-data-cli",
        "flows": ["device_code", "authorization_code"]}  # fmt: skip


def client(endpoints: list[dict] | None) -> CIDPClient:
    def answer(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/data/v1/config" and "authorization" not in request.headers
        body = {"api_version": "1", "service_version": "0.2.0", "issuer": ISSUER, "client_id": "portal-data-cli",
                "audience": "portal-data", "polaris_uri": None, "polaris_realm": "portal", "object_store_uri": None,
                "object_store_path_style": True, "capabilities": []}  # fmt: skip
        if endpoints is not None:
            body["sql_endpoints"] = endpoints
        return httpx.Response(200, json=body)

    return CIDPClient(host=HOST, token="eyJ.fixed-token.sig", env={}, transport=httpx.MockTransport(answer))


def test_ac17_published_endpoints_are_named_per_protocol():
    c = client([
        {"protocol": "trino", "url": "https://sql.example.org", "tls": True, "auth": AUTH},
        {"protocol": "flight_sql", "url": "grpc+tls://flight.example.org:443", "tls": True, "auth": AUTH},
    ])  # fmt: skip
    trino = c.sql_endpoint()
    assert (trino.protocol, trino.url, trino.tls) == ("trino", "https://sql.example.org", True)
    assert trino.auth.issuer == ISSUER and trino.auth.client_id == "portal-data-cli"
    assert trino.auth.flows == ["device_code", "authorization_code"]
    assert c.sql_endpoint("flight").url == "grpc+tls://flight.example.org:443"
    assert c.sql_endpoint("flight_sql").protocol == "flight_sql"
    assert "token" not in trino.model_dump() and "token" not in trino.auth.model_dump()


@pytest.mark.parametrize("endpoints", [None, [], [{"protocol": "trino", "url": "https://sql.example.org",
                                                    "tls": True, "auth": AUTH}]])  # fmt: skip
def test_ac17_an_unpublished_endpoint_is_a_config_error(endpoints):
    c = client(endpoints)
    with pytest.raises(ConfigError) as e:
        c.sql_endpoint("flight")
    assert e.value.code == "no_sql_endpoint"


def test_ac17_an_unknown_protocol_is_refused():
    with pytest.raises(ConfigError) as e:
        client([]).sql_endpoint("odbc")
    assert e.value.code == "bad_protocol"
