# cidp-sdk

Python SDK and `cidp` command for CIDP, the cloud independent data platform: its data service's public API,
`/api/data/v1` (OpenSpec change `data-api-sdk`). Everything
runs as you: your token reaches the service and Polaris, so grants, masks, row filters and the audit always apply. No
engine runs locally.

```sh
# from a checkout of this repository (extras: [pandas], [iceberg], [cli], [keys])
uv add "cidp-sdk[cli] @ path/to/cidp-sdk"
pip install "path/to/cidp-sdk[cli]"
# or from a built wheel (make build)
pip install "dist/cidp_sdk-0.3.0-py3-none-any.whl[cli]"
```

## Connect

Settings come from arguments, then `CIDP_*` environment variables, then a profile, then the deployment's
`/v1/config`.

```toml
# ~/.cidp/connections.toml (chmod 600; CIDP_CONFIG_FILE moves it)
default_connection_name = "dev"

[dev]
host = "https://portal.example.org"
workspace = "sales"            # auth = "browser" (the default)

[ci]
host = "https://portal.example.org"
auth = "token_env"
token_env = "CI_TOKEN"         # the variable's name, never the token (SDK only, not the CLI)

[etl]
host = "https://portal.example.org"
auth = "client_credentials"
client_id = "svc-project-etl"  # the secret from CIDP_CLIENT_SECRET

[etl-key]
host = "https://portal.example.org"
auth = "client_credentials"
client_id = "svc-project-etl"
private_key_file = "~/.cidp/svc-project-etl.pem"  # private_key_jwt: the key's path, never the key
key_id = "etl-2026-12"                            # the kid registered with the IdP
```

- A profile with `token`, `secret` or `password`, or a file that group or others can read, is refused.
- The browser login uses code and PKCE over a loopback port. The refresh token is kept only in the OS keyring, or in
  memory with a warning when there is no keyring. `client.logout()` removes it.
- Environment: `CIDP_HOST`, `CIDP_PROFILE`, `CIDP_TOKEN`, `CIDP_CLIENT_ID`, `CIDP_CLIENT_SECRET`,
  `CIDP_CLIENT_KEY_FILE`, `CIDP_CLIENT_KEY_ID`, `CIDP_WORKSPACE`.
- Tokens never appear in a `repr`, an exception or the `cidp_sdk` and `httpx` logs.

### Private key client authentication (`private_key_jwt`)

A service principal can sign in with a private key instead of a client secret (RFC 7523, OpenID Connect Core
section 9). Install the `keys` extra (`cryptography`, Apache-2.0 OR BSD-3-Clause). For every token request, client
credentials or token exchange, the SDK signs a new assertion. The IdP refuses a repeated `jti`, so an assertion is
never reused.

| | Value | CIDP IdP (dp-idp) |
|---|---|---|
| `alg` | `ES256` (EC P-256), `RS256` or `PS256` (RSA 2048 to 4096 bits) | `cidp-jose/src/assertion.rs` `AssertionAlg` |
| `iss`, `sub` | the client id | `check_claims` |
| `aud` | the issuer from the discovery document. The token endpoint is accepted too, but the IdP logs it | `client_auth.rs` |
| `jti` | 32 random bytes, new each time | `assertion_jti_use` (replay) |
| `iat`, `exp` | now, now + 60 s (the IdP allows at most 300 s and 60 s of clock skew) | `MAX_ASSERTION_LIFETIME_SECS` |
| `kid` | `key_id` / `CIDP_CLIENT_KEY_ID`; without it the client must have exactly one key | `verify_assertion` |
| `client_assertion_type` | `urn:ietf:params:oauth:client-assertion-type:jwt-bearer` | `CLIENT_ASSERTION_TYPE` |

```sh
cidp keygen ~/.cidp/svc-project-etl.pem --kid etl-2026-12   # ES256; --alg RS256 --bits 3072 for RSA
# prints the public JWK; the key file is created 0600 and never overwritten
cidp jwk ~/.cidp/svc-project-etl.pem --kid etl-2026-12      # the public JWK of an existing key
```

Register the public JWK with the IdP's admin API. It is one public JWK with a `kid` of 1 to 255 bytes; the API
refuses private members. Add it to an existing `private_key_jwt` client with `POST /admin/v1/clients/{id}/keys`
(the body is the JWK, with an `Idempotency-Key` header). Or create the client with
`auth_method: "private_key_jwt"` and `credential: {"jwk": {...}}`.

```python
from cidp_sdk import CIDPClient, PrivateKeyJwt

client = CIDPClient(host=..., client_id="svc-project-etl", private_key_file="/run/secrets/etl.pem",
                    key_id="etl-2026-12")       # or private_key=<PEM bytes>, or CIDP_CLIENT_KEY_FILE
signer = PrivateKeyJwt.from_file("svc-project-etl", "/run/secrets/etl.pem", kid="etl-2026-12")
signer.public_jwk()                             # what to register
```

- A connection has a secret or a key, never both. A kind given as an argument wins. If both come from the
  environment or a profile, you get `ambiguous_auth`.
- A key file that group or others may read gets a `RuntimeWarning`. Keys with a passphrase work only from Python
  (`PrivateKeyJwt(..., password=...)`).
- The key, its PEM and the assertions never appear in a `repr`, an error or a log.

## Use

```python
from cidp_sdk import CIDPClient

with CIDPClient("dev") as client:
    ws = client.workspace()                     # the profile's workspace
    for schema in ws.catalog().schemas:         # catalog() without a name: the home catalog
        print(schema.full_name)
    region = ws.catalog().schema("tpch").table("region").fetch()

    session = ws.session(schema="tpch")
    with session.sql("SELECT * FROM region") as result:   # still open on exit: cancelled
        df = result.to_pandas()                 # or .collect(), .to_arrow(), .pages()

    nightly = ws.project("etl").job("nightly")
    run = nightly.run_now(day="mon")
    run = nightly.wait(run.run_id, timeout=3600)  # ended: succeeded, failed, cancelled, skipped or expired
    catalog = ws.iceberg()                      # pyiceberg RestCatalog on Polaris, vended credentials
```

- Every `stable` and `preview` operation of the v1 contract is a method of a service on the client:
  `client.workspaces`, `client.tables`, `client.statements`, `client.jobs`, `client.projects` and so on (one per
  resource). `services.NOT_IN_SDK` names the few left out and why (the machine ingest routes, the quality page's
  stream and the docs page a ticket opens in a browser). `client.projects.logs(...)` reads a run's log lines as they come; `client.me.events(since=...)` your
  changes as they commit (`/v1/me/events`, stable), ending at `reset` or `reconnect`.
- A `preview` operation may still change: its first call in a process warns with `PreviewWarning`. Silence it with
  `warnings.filterwarnings("ignore", category=PreviewWarning)`.
- `client.governance` reaches a few `internal` operations as well (see [Governance](#governance)). Their first call
  in a process warns with `InternalWarning`, a subclass of `PreviewWarning`.
- `client.sql_endpoint("trino")` (or `"flight"`) names SQE's published Trino or Flight SQL address from
  `/v1/config`, with how a SQL client signs in as you (`auth.issuer`, `auth.client_id`, `auth.flows`); a deployment
  that publishes none raises `ConfigError` (`no_sql_endpoint`).
- `client.versions` gives each service's version as the deployment states it (`/v1/config`).
- Listings are iterators that follow `next_cursor`.
- `client.jobs.wait_run(...)` and `client.projects.wait_run(...)` (or `JobRef.wait` and `ProjectRef.wait`) return a
  run once it has ended, whatever its result. They follow your change stream (`/v1/me/events`, with your own token),
  read the run when it changes, and read it every `interval` seconds (default 10) whatever the stream does. With a
  `timeout` they raise `WaitTimeout` (also a `TimeoutError`); the run goes on. A statement's `Result.wait` raises
  it too.
- Errors carry `code`, `status` and `request_id`. They are `InvalidParameter`, `Unauthenticated`, `PermissionDenied`,
  `NotFound`, `Conflict`, `TooManyRequests` (with `retry_after`), `Unavailable`, `StatementFailed` and `WaitTimeout`,
  all subclasses of `CIDPError`.

### Saved charts, dashboards and Data agent spaces

Use a saved query that returns `day` and `orders`. This example creates a private dashboard and runs its widget
as the signed-in person. Sharing a dashboard does not grant access to its queries.

```python
query = client.saved_queries.get("sales", query_id)
chart = client.charts.create(
    "sales", query.id, "Orders", {"kind": "bar", "x": "day", "series": ["orders"]}, version=query.version
)
board = client.dashboards.create("sales", "Daily orders")
widget = client.dashboards.create_widget(
    "sales", board.id,
    {"page_id": board.pages[0].id, "kind": "chart", "saved_query_id": query.id, "chart_id": chart.id},
    version=board.version,
)
result = client.dashboards.run_widget("sales", board.id, widget.id)
```

Chart edits change the saved query's version. Widget edits change the dashboard's version. Read the parent
again before the next edit. If another person has changed it, `PreconditionFailed` (HTTP 412) lets you review
their changes before trying again. Space edits use the same rule with the space's own version.

Use `client.dashboards.import_dashboard("sales", payload)` for the portal import format. Inspect `unmapped` for
widgets rendered as tables. Use `client.spaces.list("sales")` to discover spaces and
`client.spaces.run_trusted("sales", space_id, query_id, values={"region": "eu"})` to run a trusted query as yourself.

### SQL alerts and project packages

An alert runs a saved query on a schedule as its owner and compares one value with a threshold.

```python
alert = client.alerts.create("sales", {
    "name": "Late orders", "saved_query_id": query.id, "column": "orders", "op": ">", "threshold": 10,
    "schedule": {"cron": "0 7 * * *", "timezone": "Europe/Amsterdam"}, "destinations": ["owner"],
})
print(client.alerts.evaluate("sales", alert.id).state)
```

`client.environments` works on a project's Python packages (preview). It saves what a notebook session installed
with `%pip install`, then locks and builds:

```python
for session in client.environments.list("sales", "etl", "main").sessions or []:
    client.environments.save_session("sales", "etl", "main", session.kernel_id)
env = client.environments.list("sales", "etl", "main").items[0]
client.environments.lock("sales", "etl", "main", base_sha=env.lock_sha)
client.environments.build("sales", "etl", "main")
```

## Governance

Column masks, row filters, governed tags and their policies, and grants and owners in one batch with a dry run. These
are `internal` operations of the data service: the data UI's own, whose public shape waits for VPFDATA-713. They may
change or go away in any release, without notice. Their first call in a process warns with `InternalWarning`.

```python
import warnings
from cidp_sdk import Conflict, InternalWarning

warnings.filterwarnings("ignore", category=InternalWarning)   # you accept that they may change

finance = client.workspace("sales").catalog("finance")
orders = finance.schema("raw").table("orders")

orders.mask("card", "MASK_SHOW_LAST_4", except_groups=["SG-Fin"])   # also unmask("card")
orders.row_filter("region = 'EU'", except_groups=["SG-Fin"])        # also clear_row_filter()
orders.governance()                     # owner, grants, masks, row filter, tags on its columns

finance.define_tag("pii", "Personal data")                          # also drop_tag("pii")
finance.tag_mask("pii", "MASK_HASH", except_groups=["SG-DPO"])      # also tag_unmask("pii")
try:
    finance.tag_row_filter("pii", "country = 'NL'", groups=["SG-Support"])   # also tag_clear_row_filter("pii")
except Conflict as e:
    print(e.code, e.details)            # row_filter_conflict {'table': ..., 'filter': ..., 'conflicts_with': ...}

gov = finance.governance()
gov.tags()                              # .items, .policies (tag policies on in this deployment), .can_manage
gov.preview({"op": "grant", "schema": "raw", "group": "SG-A", "privilege": "SELECT"})   # a dry run
gov.apply({"op": "grant", "schema": "raw", "group": "SG-A", "privilege": "SELECT"},
          {"op": "mask", "schema": "raw", "table": "orders", "column": "email", "mask_type": "MASK_NULL"})
```

- Each helper applies one change. `apply` and `preview` take 1 to 50 changes, all or nothing. A change is a dict or a
  `GovernanceChange` (`cidp_sdk._models`), and its fields left as `None` are not sent. Its `op` is one of `grant`,
  `revoke`, `transfer`, `clear_owner`, `forget`, `mask`, `unmask`, `row_filter`, `clear_row_filter`, `tag_define`,
  `tag_drop`, `tag_mask`, `tag_unmask`, `tag_row_filter` or `tag_clear_row_filter`.
- A change names the schema with `schema`, but the answers (`PermissionsOut`, `PreviewOut.suggestions`) call it
  `namespace`.
- The same calls sit on the service: `client.governance.get(ws, catalog, schema=, table=)`, `tags(ws, catalog)`,
  `apply(ws, catalog, changes)` and `preview(ws, catalog, changes)`.
- The mask types are listed in `services.MASK_TYPES`: `MASK`, `MASK_SHOW_LAST_4`, `MASK_SHOW_FIRST_4`, `MASK_HASH`,
  `MASK_NULL` and `MASK_DATE_SHOW_YEAR`. The SDK does not check them; the service answers 422 for any other.
- Refusals: `Conflict` (409) for `row_filter_conflict`, `row_filter_unchecked`, `mask_conflict` and `foreign_policy`,
  each with its names in `details`. Tag masks and row filters are also a 409 (code `conflict`) when the deployment
  has tag policies off. `InvalidParameter` is 400 or 422, `NotFound` a tag the catalog does not have.
- `cidp api` does not list these operations.

## Command line

The `cli` extra installs `cidp` (OpenSpec change `data-cli`): every command is a v1 call through the SDK, with
the same connection settings.

```sh
cidp login                                  # browser sign-in; the refresh token goes to the OS keyring
cidp -w sales tables list tpch -o csv
cidp sql "SELECT count(*) FROM tpch.region" # or -f query.sql, or stdin; Ctrl-C cancels the statement
cidp jobs run etl nightly -P day=mon --wait # exits 9 unless the run succeeded
```

Every public operation of the v1 contract is reachable with `cidp api` (OpenSpec change `data-cli-coverage`), the
way `databricks api` works. The operation list comes from the SDK's `_operations.py`:

```sh
cidp api list --service projects            # operation id, method, path, stability
cidp api describe tables_get                # its parameters and how to call it
cidp api call tables_get -p catalog=sales -p schema=tpch -p table=region
cidp api call saved_queries_create -b @query.json   # -b JSON, @file or - (stdin)
cidp api call volumes_files_upload -p catalog=sales -p schema=raw -p volume=docs -q path=a.csv -b @a.csv
                                              # a raw body (uploads) streams from the file
```

`-p` fills a path parameter (`workspace` defaults to the connection's), `-q` a query parameter. An unknown or
missing parameter exits 3, and so does a stream operation (`cidp api describe` names the command to use). `--idempotency-key`, `--if-match`, `--accept` and `--out` set what their names say. A
`DELETE` asks first; `--yes` skips the question, and without a terminal the call exits 2 unless `--yes` is given.

Curated commands for daily work:

```sh
cidp auth profiles|env|describe          # connection profiles, non-secret env vars, active user
cidp fs ls dbfs:/Volumes/sales/landing/raw
cidp fs cp local.csv dbfs:/Volumes/sales/landing/raw/in/local.csv --overwrite
cidp fs rm dbfs:/Volumes/sales/landing/raw/in/local.csv --yes
cidp fs mkdir dbfs:/Volumes/sales/landing/raw/archive
cidp projects list|get|create|update|delete
cidp projects update etl --name "Daily orders" --description "Orders by day"
cidp projects update etl --default-branch release  # deploy jobs from this branch
cidp projects update etl --git-url https://git.example.org/team/etl.git  # use a personal Git credential
cidp projects update etl --remove-remote           # keep commits in the service
cidp workspace ls etl                    # also import, export, delete, mkdirs on project files
cidp runs start etl dbt.build --path dbt_project.yml --wait   # also list, get, cancel
cidp runs logs etl <run-id> --follow     # stdout lines to stdout, stderr lines to stderr
cidp jobs list|get|update|deploy|run|runs|retry
cidp bundle validate etl --target dev    # as `databricks bundle validate`; exits 1 on errors, nothing changes
cidp bundle deploy etl --target dev      # deploy the default branch's bundle; exits 1 on errors
cidp bundle run etl nightly --wait       # run a deployed bundle job
cidp bundle destroy etl --yes            # undeploy every job; history stays
cidp secrets scopes list|create|delete
cidp secrets list [scope]                # metadata only; values are never printed
cidp secrets put API_KEY --scope app --from-file -   # stdin, file or hidden prompt; never a CLI arg
cidp warehouses list|get|start|stop|bind|engines     # alias: `cidp compute`
cidp catalogs list|get|create|update|delete
cidp schemas list|get|create|delete
cidp tables list|get|create|update|delete
cidp grants list catalog sales
cidp grants add schema sales.tpch SG-Analysts SELECT "USE SCHEMA"   # or remove
cidp volumes ls raw.docs                 # also list, put, get (get streams: never whole in memory)
cidp ingest orders.csv --table tpch.orders --mode append   # into the home catalog
cidp ingest orders.csv --table tpch.orders --catalog finance   # into another read-write catalog
cidp statements submit|get|cancel|result
cidp events --since <id>                 # your changes as they commit, until Ctrl-C
```

- `--output` (`-o`): `table` (default, at most 1,000 rows), `text` (Databricks alias for readable text), `json`, `jsonl`
  or `csv`. Results go to stdout; notes and errors go to stderr.
- `--debug`: logs HTTP method, path, status and request id to stderr with tokens and secrets redacted.
- Exit codes: 2 usage, 3 configuration, 4 not signed in, 5 permission denied, 6 not found, 7 conflict, 8 too many
  requests, 9 statement or job run failed, 10 outcome unknown (a write may or may not have happened: check before
  you repeat it), 130 interrupted. Exit 2 is also an unconfirmed `DELETE` without a
  terminal.
- There is no option for a token or secret. The CLI signs in as you (`cidp login`, a browser) or as a service
  principal (`CIDP_CLIENT_ID` and `CIDP_CLIENT_SECRET` or `CIDP_CLIENT_KEY_FILE`, or a `client_credentials`
  profile). A bare token
  (`CIDP_TOKEN`, a `token_env` profile) is refused with exit 3 (`token_not_for_cli`): it cannot be renewed, so a long
  command would fail when it expires. The SDK still accepts one.
- Exit code 1: the command ran but what it asked for did not happen (a deploy with errors, an upload not staged or
  not loaded, a question answered no).

### Databricks CLI mapping

| Databricks CLI | `cidp` CLI | Notes / gaps |
|---|---|---|
| `--profile NAME`, `-o json\|text`, `--debug` | `--profile NAME`, `-o json\|text`, `--debug` | Also supports `-o table\|jsonl\|csv`; `--debug` always redacts tokens and secrets. |
| `databricks api <method> <path>` | `cidp api list\|describe\|call <operationId>` | Addressed by OpenAPI `operationId` rather than raw URL path. |
| `databricks auth profiles` | `cidp auth profiles` | Reads `~/.cidp/connections.toml` (`CIDP_CONFIG_FILE`). |
| `databricks auth env` | `cidp auth env` | Emits non-secret `CIDP_*` variables only; never emits tokens or client secrets. |
| `databricks auth describe` | `cidp auth describe` | Shows resolved connection and `GET /v1/me` identity. |
| `databricks auth login` | `cidp auth login` / `cidp login` | Browser PKCE, `--device` (RFC 8628), or `--exchange` (RFC 8693). |
| `databricks auth token` | `cidp auth token` *(refused, exit 3)* | **Deliberate gap (CLI-2):** `cidp` never prints raw bearer tokens to stdout; use `cidp api` or `CIDPClient`. |
| `databricks fs ls\|cp\|rm\|mkdir` | `cidp fs ls\|cp\|rm\|mkdir` | Supports `dbfs:/Volumes/...` and `/Volumes/...`. **Gap:** no legacy `dbfs:/` root outside `/Volumes`; `mkdir` checks `WRITE VOLUME` (folders are virtual in object storage). |
| `databricks bundle validate\|deploy\|run\|destroy` | `cidp bundle validate\|deploy\|run\|destroy <project>` | Scoped to a Git-backed project slug; no local `bundle init` or unpushed local-dir sync yet. |
| `databricks secrets list-scopes\|create-scope\|delete-scope` | `cidp secrets scopes list\|create\|delete` | Workspace-scoped secret scopes. |
| `databricks secrets list-secrets\|put-secret\|delete-secret` | `cidp secrets list\|put\|delete` | `put` reads from stdin, `--from-file`, or a hidden prompt (never a CLI arg); values are never printed. |
| `databricks warehouses` / `clusters` | `cidp warehouses` / `cidp compute` (`list\|get\|start\|stop\|bind\|engines`) | Maps to CIDP compute profiles and SQL query engines (`GET /v1/query-engines`). **Gap:** no ad-hoc cluster creation or autoscaling resize via CLI. |
| `databricks workspace ls\|import\|export\|delete\|mkdirs` | `cidp workspace ls\|import\|export\|delete\|mkdirs <project> ...` | Maps to Git-backed project branches; `import --commit` commits and pushes; `mkdirs` writes `.gitkeep`. **Gap:** no binary `.dbc` import in `workspace` (use `cidp api call projects_import_dbc`). |
| `databricks catalogs list\|get\|create\|update\|delete` | `cidp catalogs list\|get\|create\|update\|delete` | Supports metastore catalogs (`--owner-group`) and workspace-isolated catalogs (`--in-workspace`). |
| `databricks schemas list\|get\|create\|delete` | `cidp schemas list\|get\|create\|delete` | `delete --force` sends `confirm=<schema>` for non-empty schemas. |
| `databricks tables list\|get\|delete` | `cidp tables list\|get\|create\|update\|delete` | `create` and `delete` run SQL (`CREATE TABLE` / `DROP TABLE`) as you; `update` updates classifications. |
| `databricks jobs list\|get\|update\|run-now\|list-runs` | `cidp jobs list\|get\|update\|run\|runs\|retry\|deploy` | **Gap:** jobs are declarative in Git (`databricks.yml`/`project.yml`), so job creation and removal use `cidp bundle deploy` / `cidp bundle destroy` rather than imperative `jobs create`/`jobs delete`. |
| `databricks grants get\|update` | `cidp grants list\|add\|remove` | Grants on `catalog`, `schema`, `table`, or `view`. |
| `databricks sql` | `cidp sql` / `cidp statements submit\|get\|cancel\|result` | Async statement execution as you; Ctrl-C cancels. |

## Develop

```sh
make install          # uv sync --all-extras: a .venv with every extra, pytest and ruff
make test             # pytest
make service-workflows  # optional, requires Docker and the data service dev environment
make lint             # ruff check + ruff format --check
make build            # sdist and wheel in dist/
```

- `contract/openapi-v1.json` is a copy of the data service's public contract (`services/data/openapi-v1.json` in
  ai-portal-data). `make contract` refreshes it from `../ai-portal-data` (`SERVICE_REPO=...` for another checkout).
- `_models.py` and `_operations.py` (each operation's method, path, stability and service) are generated from
  `contract/openapi-v1.json`: run `make sdk-models` and never edit them by hand. `INTERNAL_IN_SDK` in
  `scripts/sdk_models.py` names the `internal` operations the SDK calls all the same. They go to
  `INTERNAL_OPERATIONS`, apart from the public `OPERATIONS`, and the models they reach are generated too. `make sdk-models-check` fails when
  they are stale.
- `tests/test_services.py` fails when a public operation has no method and is not in `NOT_IN_SDK`, when a method
  sends another method or path than its operation, or when `_operations.py` is stale.
- `make service-workflows SERVICE_REPO=../ai-portal-data` runs this SDK against the v1 application with a
  temporary PostgreSQL database, local Git repositories and a simulated query engine. It checks project history,
  dashboard access and trusted queries. Use a checkout matching the contract.
- The contract test that runs the SDK against the real v1 app (`tests/test_sdk_dbx_migrator_contract.py`, dbx-migrator's
  team) needs the
  data service and its Postgres fixtures, so it stays in ai-portal-data.

## Changes

### 0.3.0

Renamed to CIDP (cloud independent data platform), with no aliases for the old names:

- package `portal-data-sdk` / `portal_data_sdk` is now `cidp-sdk` / `cidp_sdk`;
- `PortalClient` and `PortalError` are now `CIDPClient` and `CIDPError`;
- the `portal` command is now `cidp`;
- environment variables `PORTAL_*` are now `CIDP_*`;
- the profile file `~/.portal/connections.toml` is now `~/.cidp/connections.toml` (move it);
- the keyring service is now `cidp-sdk`: sign in again with `cidp login`.

Server-side names (the `portal-data-cli` client, `/api/data/v1`, the `portal.data.*` events) do not change.

## License

Apache License 2.0: see [LICENSE](LICENSE).
