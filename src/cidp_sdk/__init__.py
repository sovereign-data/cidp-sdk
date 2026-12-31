"""Python SDK for the data service's public API v1 (OpenSpec change data-api-sdk).

from cidp_sdk import CIDPClient

with CIDPClient("prod") as client:
    rows = client.workspace("sales").sql("select 1 as x").collect()
"""

__version__ = "0.3.0"

from cidp_sdk.auth import DeviceLogin, DevicePrompt, UpstreamTokenExchange  # noqa: E402
from cidp_sdk.client import CIDPClient  # noqa: E402
from cidp_sdk.client_assertion import PrivateKeyJwt  # noqa: E402
from cidp_sdk.errors import (  # noqa: E402
    CIDPError,
    ConfigError,
    Conflict,
    InternalWarning,
    InvalidParameter,
    NotFound,
    OutcomeUnknown,
    PermissionDenied,
    PreconditionFailed,
    PreviewWarning,
    StatementFailed,
    TooManyRequests,
    TransportError,
    Unauthenticated,
    Unavailable,
    WaitTimeout,
    raise_for_outcome,
)
from cidp_sdk.session import Result, Session  # noqa: E402
from cidp_sdk.spark import SparkTokenInterceptor  # noqa: E402

__all__ = [
    "ConfigError", "Conflict", "DeviceLogin", "DevicePrompt", "InvalidParameter", "NotFound", "PermissionDenied",
    "PrivateKeyJwt",
    "CIDPClient", "CIDPError", "InternalWarning", "OutcomeUnknown", "PreconditionFailed", "PreviewWarning",
    "Result", "Session", "SparkTokenInterceptor", "StatementFailed", "TooManyRequests", "TransportError",
    "Unauthenticated", "Unavailable", "UpstreamTokenExchange", "WaitTimeout", "__version__", "raise_for_outcome",
]  # fmt: skip
