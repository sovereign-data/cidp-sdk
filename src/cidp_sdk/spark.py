"""Spark Connect with live token renewal (OpenSpec change data-identity-chain-all-paths IC-3, D7).

Every Spark Connect gRPC call carries the caller's current bearer token from the client's ``TokenSource`` as
``("authorization", "Bearer <token>")``. As the access token nears expiry, ``TokenSource.token()`` refreshes it
automatically (through ``BrowserLogin``, ``DeviceLogin``, ``ClientCredentials`` or ``UpstreamTokenExchange``), so the
Spark gateway's handover renews the engine seamlessly past 5 minutes without reconnecting. If the gateway still answers
``UNAUTHENTICATED`` (for example after a clock skew or early rotation), the interceptor calls ``TokenSource.refresh()``
and retries the RPC once with the new token.

Neither ``pyspark`` nor ``grpcio`` is a required runtime dependency of ``cidp-sdk``: ``SparkTokenInterceptor`` and
``spark_headers`` work with or without them, and ``channel_builder`` / ``session`` import ``pyspark`` and ``grpc`` only
when called.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from typing import Any
from urllib.parse import urlparse

from cidp_sdk._http import TokenSource
from cidp_sdk.errors import ConfigError

try:
    import grpc as _grpc

    _INTERCEPTOR_BASES: tuple[type, ...] = (
        _grpc.UnaryUnaryClientInterceptor,
        _grpc.UnaryStreamClientInterceptor,
        _grpc.StreamUnaryClientInterceptor,
        _grpc.StreamStreamClientInterceptor,
    )
    _CALL_DETAILS_BASES: tuple[type, ...] = (_grpc.ClientCallDetails,)
except ImportError:  # pragma: no cover - optional runtime dependency
    _grpc = None  # type: ignore[assignment]
    _INTERCEPTOR_BASES = ()
    _CALL_DETAILS_BASES = ()

MAX_RETRY_BUFFER = 64  # cap buffered items for stream-* UNAUTHENTICATED retries so large uploads stay bounded


class _ClientCallDetails(*_CALL_DETAILS_BASES):  # type: ignore[misc]
    """Clone of ``grpc.ClientCallDetails`` with updated call metadata."""

    def __init__(
        self,
        method: Any,
        timeout: Any,
        metadata: tuple[tuple[str, str], ...],
        credentials: Any,
        wait_for_ready: Any,
        compression: Any,
    ):
        self.method = method
        self.timeout = timeout
        self.metadata = metadata
        self.credentials = credentials
        self.wait_for_ready = wait_for_ready
        self.compression = compression


def _clean_extra(extra_headers: Mapping[str, str] | None) -> tuple[tuple[str, str], ...]:
    if not extra_headers:
        return ()
    return tuple((k.lower(), v) for k, v in extra_headers.items() if k.lower() != "authorization")


def _merge_metadata(
    existing: Iterable[tuple[str, str]] | None,
    token: str,
    extra: tuple[tuple[str, str], ...],
) -> tuple[tuple[str, str], ...]:
    drop = {"authorization", *(k for k, _ in extra)}
    md = [(k, v) for k, v in (existing or ()) if k.lower() not in drop]
    md.append(("authorization", f"Bearer {token}"))
    md.extend(extra)
    return tuple(md)


def _is_unauthenticated_code(code: Any) -> bool:
    if code is None:
        return False
    if _grpc is not None and code == _grpc.StatusCode.UNAUTHENTICATED:
        return True
    return getattr(code, "name", None) == "UNAUTHENTICATED" or code == "UNAUTHENTICATED"


def _is_unauthenticated(exc: BaseException) -> bool:
    code_fn = getattr(exc, "code", None)
    if callable(code_fn):
        try:
            return _is_unauthenticated_code(code_fn())
        except Exception:
            return False
    return False


def _response_unauthenticated(response: Any) -> bool:
    """True when a returned gRPC Call/Future already completed with ``UNAUTHENTICATED``."""
    done_fn = getattr(response, "done", None)
    if callable(done_fn):
        try:
            if not done_fn():
                return False
        except Exception:
            return False
    code_fn = getattr(response, "code", None)
    if callable(code_fn):
        try:
            return _is_unauthenticated_code(code_fn())
        except Exception:
            return False
    return False


class _ReplayableStream:
    """Records a client request stream up to ``MAX_RETRY_BUFFER`` items so an early ``UNAUTHENTICATED`` can retry."""

    def __init__(self, source: Iterable[Any]):
        self._sequence: Sequence[Any] | None = source if isinstance(source, list | tuple) else None
        self._iter: Iterator[Any] | None = None if self._sequence is not None else iter(source)
        self._buffer: list[Any] = []
        self._overflow = False

    @property
    def can_replay(self) -> bool:
        return self._sequence is not None or not self._overflow

    def __iter__(self) -> Iterator[Any]:
        if self._sequence is not None:
            return iter(self._sequence)
        return self

    def __next__(self) -> Any:
        assert self._iter is not None
        item = next(self._iter)
        if not self._overflow:
            if len(self._buffer) < MAX_RETRY_BUFFER:
                self._buffer.append(item)
            else:
                self._buffer.clear()
                self._overflow = True
        return item

    def replay(self) -> Iterator[Any]:
        if self._sequence is not None:
            return iter(self._sequence)
        assert self._iter is not None
        return itertools.chain(self._buffer, self._iter)


class _RetryingStream:
    """Proxy around a server-streaming gRPC call that retries once on ``UNAUTHENTICATED`` before the first item."""

    def __init__(self, stream: Any, retry: Callable[[], Any]):
        self._stream = stream
        self._retry: Callable[[], Any] | None = retry
        self._yielded = False

    def __iter__(self) -> _RetryingStream:
        return self

    def __next__(self) -> Any:
        while True:
            try:
                item = next(self._stream)
            except StopIteration:
                raise
            except BaseException as exc:
                if not self._yielded and self._retry is not None and _is_unauthenticated(exc):
                    retry = self._retry
                    self._retry = None
                    replacement = retry()
                    if replacement is not None:
                        self._stream = replacement
                        continue
                raise
            self._yielded = True
            return item

    def __getattr__(self, name: str) -> Any:
        return getattr(self._stream, name)


def spark_headers(tokens: TokenSource, *, extra_headers: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """Fresh gRPC metadata carrying the caller's current bearer token (and any extra headers)."""
    return [("authorization", f"Bearer {tokens.token()}"), *_clean_extra(extra_headers)]


class SparkTokenInterceptor(*_INTERCEPTOR_BASES):  # type: ignore[misc]
    """gRPC client interceptor injecting a fresh bearer token on every RPC and retrying once on ``UNAUTHENTICATED``."""

    def __init__(self, tokens: TokenSource, *, extra_headers: Mapping[str, str] | None = None):
        self._tokens = tokens
        self._extra = _clean_extra(extra_headers)

    def __repr__(self) -> str:
        return "SparkTokenInterceptor()"

    def headers(self) -> list[tuple[str, str]]:
        return [("authorization", f"Bearer {self._tokens.token()}"), *self._extra]

    def _with_token(self, details: Any) -> _ClientCallDetails:
        md = _merge_metadata(getattr(details, "metadata", None), self._tokens.token(), self._extra)
        return _ClientCallDetails(
            method=getattr(details, "method", ""),
            timeout=getattr(details, "timeout", None),
            metadata=md,
            credentials=getattr(details, "credentials", None),
            wait_for_ready=getattr(details, "wait_for_ready", None),
            compression=getattr(details, "compression", None),
        )

    def intercept_unary_unary(self, continuation: Callable[..., Any], client_call_details: Any, request: Any) -> Any:
        try:
            response = continuation(self._with_token(client_call_details), request)
        except BaseException as exc:
            if _is_unauthenticated(exc) and self._tokens.refresh():
                return continuation(self._with_token(client_call_details), request)
            raise
        if _response_unauthenticated(response) and self._tokens.refresh():
            return continuation(self._with_token(client_call_details), request)
        return response

    def intercept_unary_stream(self, continuation: Callable[..., Any], client_call_details: Any, request: Any) -> Any:
        try:
            stream = continuation(self._with_token(client_call_details), request)
        except BaseException as exc:
            if _is_unauthenticated(exc) and self._tokens.refresh():
                return continuation(self._with_token(client_call_details), request)
            raise
        if _response_unauthenticated(stream) and self._tokens.refresh():
            return continuation(self._with_token(client_call_details), request)

        def retry() -> Any:
            if not self._tokens.refresh():
                return None
            return continuation(self._with_token(client_call_details), request)

        return _RetryingStream(stream, retry)

    def intercept_stream_unary(
        self,
        continuation: Callable[..., Any],
        client_call_details: Any,
        request_iterator: Iterable[Any],
    ) -> Any:
        req = _ReplayableStream(request_iterator)
        try:
            response = continuation(self._with_token(client_call_details), req)
        except BaseException as exc:
            if _is_unauthenticated(exc) and req.can_replay and self._tokens.refresh():
                return continuation(self._with_token(client_call_details), req.replay())
            raise
        if _response_unauthenticated(response) and req.can_replay and self._tokens.refresh():
            return continuation(self._with_token(client_call_details), req.replay())
        return response

    def intercept_stream_stream(
        self,
        continuation: Callable[..., Any],
        client_call_details: Any,
        request_iterator: Iterable[Any],
    ) -> Any:
        req = _ReplayableStream(request_iterator)
        try:
            stream = continuation(self._with_token(client_call_details), req)
        except BaseException as exc:
            if _is_unauthenticated(exc) and req.can_replay and self._tokens.refresh():
                return continuation(self._with_token(client_call_details), req.replay())
            raise
        if _response_unauthenticated(stream) and req.can_replay and self._tokens.refresh():
            return continuation(self._with_token(client_call_details), req.replay())

        def retry() -> Any:
            if not (req.can_replay and self._tokens.refresh()):
                return None
            return continuation(self._with_token(client_call_details), req.replay())

        return _RetryingStream(stream, retry)


def channel_builder(
    remote: str,
    tokens: TokenSource,
    *,
    extra_headers: Mapping[str, str] | None = None,
) -> Any:
    """A PySpark ``ChannelBuilder`` for ``remote`` (``sc://...``) with live bearer-token renewal on every RPC."""
    if not remote.startswith("sc://"):
        raise ConfigError(f"Spark Connect remote must be an sc:// URL, not {remote!r}", code="invalid_spark_remote")
    try:
        import grpc
        from pyspark.sql.connect.client import DefaultChannelBuilder
    except ImportError:
        raise ConfigError(
            "Spark Connect needs pyspark and grpcio: pip install 'pyspark-client'",
            code="no_spark",
        ) from None

    extra = _clean_extra(extra_headers)
    interceptor = SparkTokenInterceptor(tokens, extra_headers=extra_headers)

    class _CIDPChannelBuilder(DefaultChannelBuilder):
        def __repr__(self) -> str:
            return f"CIDPChannelBuilder(target={urlparse(remote).netloc!r})"

        def metadata(self) -> list[tuple[str, str]]:
            return list(_merge_metadata(super().metadata(), tokens.token(), extra))

        def toChannel(self) -> Any:  # noqa: N802 - PySpark's method name
            return grpc.intercept_channel(super().toChannel(), interceptor)

    return _CIDPChannelBuilder(remote)


def session(
    remote: str,
    tokens: TokenSource,
    *,
    catalog: str | None = None,
    schema: str | None = None,
    extra_headers: Mapping[str, str] | None = None,
) -> Any:
    """Open a PySpark Spark Connect ``SparkSession`` against ``remote`` using live bearer-token renewal."""
    builder = channel_builder(remote, tokens, extra_headers=extra_headers)
    try:
        from pyspark.sql.connect.session import SparkSession
    except ImportError:
        raise ConfigError(
            "Spark Connect needs pyspark and grpcio: pip install 'pyspark-client'",
            code="no_spark",
        ) from None

    sb = SparkSession.builder
    if hasattr(sb, "channelBuilder"):
        s = sb.channelBuilder(builder).getOrCreate()
    else:
        s = SparkSession(connection=builder)
    if catalog:
        s.catalog.setCurrentCatalog(catalog)
    if schema:
        s.catalog.setCurrentDatabase(schema)
    return s
