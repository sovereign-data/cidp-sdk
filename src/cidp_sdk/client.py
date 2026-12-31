"""``CIDPClient``: one connection to a data service's public API v1 (design A4, A5)."""

from __future__ import annotations

import os
import time
import webbrowser
from collections.abc import Callable, Mapping
from typing import TYPE_CHECKING, Any

import httpx

from cidp_sdk import _models as m
from cidp_sdk import auth, config, iceberg, services, spark
from cidp_sdk._http import Http, TokenSource
from cidp_sdk.client_assertion import PrivateKeyJwt
from cidp_sdk.errors import ConfigError
from cidp_sdk.objects import WorkspaceRef

if TYPE_CHECKING:
    from pyiceberg.catalog.rest import RestCatalog


class CIDPClient:
    """Connect as in Snowflake's Python API: arguments, then ``CIDP_*`` environment variables, then a profile.

    ``transport`` replaces the network for both the service and the issuer (tests, a proxy). The deployment's
    ``/v1/config`` is read once, without a token; it names the issuer, the public client and Polaris.

    A service principal authenticates with ``client_secret`` or, for ``private_key_jwt``, with ``private_key`` (PEM)
    or ``private_key_file`` and the registered ``key_id``; each request then carries a new signed assertion.
    """

    def __init__(self, profile: str | None = None, *, host: str | None = None, token: str | None = None,
                 client_id: str | None = None, client_secret: str | None = None,
                 upstream_token: str | Callable[[], str] | None = None, upstream_idp: str | None = None,
                 audience: str | None = None, device: bool = False, private_key: bytes | str | None = None,
                 private_key_file: str | os.PathLike[str] | None = None, key_id: str | None = None,
                 device_notify: Callable[[auth.DevicePrompt], Any] | None = None, workspace: str | None = None,
                 env: Mapping[str, str] | None = None, transport: httpx.BaseTransport | None = None,
                 timeout: float = 60.0, verify: Any = True, opener: Callable[[str], Any] = webbrowser.open,
                 clock: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], Any] = time.sleep):  # fmt: skip
        self.connection = config.resolve(profile=profile, host=host, token=token, client_id=client_id,
                                         client_secret=client_secret, workspace=workspace, device=device,
                                         upstream_token=upstream_token, upstream_idp=upstream_idp,
                                         private_key=private_key, private_key_file=private_key_file, key_id=key_id,
                                         env=env)  # fmt: skip
        self._http = Http(self.connection.host, None, transport=transport, timeout=timeout, verify=verify)
        self._idp = httpx.Client(transport=transport, timeout=timeout, verify=verify, follow_redirects=False)
        try:
            self.config: m.ConfigInfo = services.Config(self._http).get()
            self.tokens: TokenSource = self._tokens(
                opener,
                clock,
                sleep,
                device_notify=device_notify,
                upstream_token=upstream_token,
                upstream_idp=upstream_idp,
                audience=audience,
            )
        except BaseException:
            self.close()
            raise
        self._http.use(self.tokens)

        h = self._http
        # catalog
        self.workspaces = services.Workspaces(h)
        self.catalogs = services.Catalogs(h)
        self.storage_locations = services.StorageLocations(h)
        self.schemas = services.Schemas(h)
        self.tables = services.Tables(h)
        self.views = services.Views(h)
        self.volumes = services.Volumes(h)
        self.search = services.Search(h)
        # sql
        self.statements = services.Statements(h)
        self.query_engines = services.QueryEngines(h)
        self.compute_profiles = services.ComputeProfiles(h)
        self.query_history = services.QueryHistory(h)
        self.saved_queries = services.SavedQueries(h)
        self.spaces = services.Spaces(h)
        self.charts = services.Charts(h)
        self.alerts = services.Alerts(h)
        self.environments = services.ProjectEnvironments(h)
        self.dashboards = services.Dashboards(h)
        # governance
        self.permissions = services.Permissions(h)
        self.governance = services.Governance(h)  # internal: masks, row filters, governed tags
        self.contracts = services.Contracts(h)
        self.quality = services.Quality(h)
        self.lineage = services.Lineage(h)
        self.glossary = services.Glossary(h)
        # projects, jobs, ingest
        self.projects = services.Projects(h)
        self.jobs = services.Jobs(h)
        self.uploads = services.Uploads(h)
        # the caller, secrets, notifications, operations
        self.me = services.Me(h)
        self.secret_scopes = services.SecretScopes(h)
        self.notifications = services.Notifications(h)
        self.system = services.System(h)
        self.audit = services.Audit(h)
        self.templates = services.Templates(h)
        self.admin = services.Admin(h)

    @property
    def versions(self) -> dict[str, str]:
        """Each service of the deployment's API and its version (``x-service-versions``), as ``/v1/config`` says."""
        return dict(self.config.service_versions or {})

    def sql_endpoint(self, protocol: str = "trino") -> m.SqlEndpoint:
        """Where SQE's own SQL protocol is published (``/v1/config``, data-api-consistency C21): ``"trino"`` or
        ``"flight"`` (``"flight_sql"``), with how a client signs in as the person (the realm, the public client and its
        flows), never a token. Raises ``ConfigError`` (``no_sql_endpoint``) when the deployment publishes none."""
        wanted = {"trino": "trino", "flight": "flight_sql", "flight_sql": "flight_sql"}.get(protocol)
        if wanted is None:
            raise ConfigError(f"Unknown SQL protocol {protocol!r}: use 'trino' or 'flight'", code="bad_protocol")
        for endpoint in self.config.sql_endpoints or []:
            if endpoint.protocol == wanted:
                return endpoint
        raise ConfigError(f"The deployment publishes no {wanted} endpoint", code="no_sql_endpoint")

    def _tokens(
        self,
        opener: Callable[[str], Any],
        clock: Callable[[], float],
        sleep: Callable[[float], Any],
        *,
        device_notify: Callable[[auth.DevicePrompt], Any] | None = None,
        upstream_token: str | Callable[[], str] | None = None,
        upstream_idp: str | None = None,
        audience: str | None = None,
    ) -> TokenSource:
        c = self.connection
        if c.auth == "token":
            assert c.token is not None
            return auth.StaticToken(c.token)
        endpoints = auth._Endpoints(self.config.issuer, self._idp)
        if c.auth == "client_credentials":
            assert c.client_id is not None
            return auth.ClientCredentials(endpoints, c.client_id, self._credential(), self._idp, clock)
        if c.auth == "token_exchange":
            effective_upstream = upstream_token if upstream_token is not None else c.upstream_token
            assert c.client_id is not None and effective_upstream is not None
            return auth.UpstreamTokenExchange(
                endpoints,
                c.client_id,
                self._credential(),
                effective_upstream,
                self._idp,
                audience=audience,
                upstream_idp=upstream_idp or c.upstream_idp,
                clock=clock,
            )
        client_id = c.client_id or self.config.client_id
        if not client_id:
            raise ConfigError("The deployment names no public client for a browser sign-in", code="no_client_id")
        store = auth.TokenStore(f"{c.host}|{c.profile or 'default'}")
        if c.auth == "device":
            return auth.DeviceLogin(
                endpoints,
                client_id,
                store,
                self._idp,
                notify=device_notify,
                clock=clock,
                sleep=sleep,
            )
        return auth.BrowserLogin(endpoints, client_id, store, self._idp, opener=opener, clock=clock)

    def _credential(self) -> auth.ClientCredential:
        """The confidential client's secret, or a ``PrivateKeyJwt`` signer from its key."""
        c = self.connection
        assert c.client_id is not None
        if c.private_key is not None:
            return PrivateKeyJwt(c.client_id, c.private_key, kid=c.key_id)
        if c.private_key_file is not None:
            return PrivateKeyJwt.from_file(c.client_id, c.private_key_file, kid=c.key_id)
        assert c.client_secret is not None
        return c.client_secret

    def __repr__(self) -> str:
        return f"CIDPClient(host={self.connection.host!r}, auth={self.connection.auth!r})"

    def __enter__(self) -> CIDPClient:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        self._http.close()
        self._idp.close()

    def workspace(self, slug: str | None = None) -> WorkspaceRef:
        """A workspace handle; without a slug, the connection's ``workspace``."""
        slug = slug or self.connection.workspace
        if not slug:
            raise ConfigError("No workspace: pass one, set CIDP_WORKSPACE or add it to the profile",
                              code="no_workspace")  # fmt: skip
        return WorkspaceRef(self, slug)

    def logout(self) -> None:
        """Forget a browser or device sign-in (its refresh token in the keyring)."""
        if isinstance(self.tokens, auth._InteractiveLogin):
            self.tokens.logout()

    def iceberg(self, workspace: str | None = None, catalog: str | None = None) -> RestCatalog:
        """A pyiceberg catalog on Polaris for one of the workspace's catalogs (None: its home), as the caller."""
        ws = self.workspace(workspace)
        name = catalog or ws.home_catalog
        return iceberg.catalog(self.config, name, self.tokens, polaris_uri=self.connection.polaris_uri)

    def spark_headers(self, *, extra_headers: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
        """Fresh Spark Connect gRPC metadata carrying the caller's current bearer token."""
        return spark.spark_headers(self.tokens, extra_headers=extra_headers)

    def spark_token_interceptor(
        self,
        *,
        extra_headers: Mapping[str, str] | None = None,
    ) -> spark.SparkTokenInterceptor:
        """A gRPC client interceptor that injects a fresh bearer token on every Spark Connect RPC and renews on
        ``UNAUTHENTICATED``."""
        return spark.SparkTokenInterceptor(self.tokens, extra_headers=extra_headers)

    def spark_session(
        self,
        remote: str | None = None,
        *,
        workspace: str | None = None,
        catalog: str | None = None,
        schema: str | None = None,
        extra_headers: Mapping[str, str] | None = None,
    ) -> Any:
        """A PySpark Spark Connect session against ``remote`` (or ``SPARK_REMOTE``) with live bearer-token renewal."""
        target = remote or os.environ.get("SPARK_REMOTE") or getattr(self.config, "spark_uri", None)
        if not isinstance(target, str) or not target:
            raise ConfigError(
                "No Spark Connect remote: pass remote='sc://...' or set SPARK_REMOTE",
                code="no_spark_remote",
            )
        if workspace is not None and catalog is None:
            catalog = self.workspace(workspace).home_catalog
        return spark.session(target, self.tokens, catalog=catalog, schema=schema, extra_headers=extra_headers)
