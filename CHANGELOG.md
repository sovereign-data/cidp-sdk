# Changelog

## Unreleased

- `private_key_jwt` client authentication (RFC 7523, OpenID Connect Core section 9) for service principals,
  next to client secrets (VPFDATA-1336, VPFDATA-1404). `CIDPClient(private_key_file=..., key_id=...)`,
  `private_key=<PEM>`, `CIDP_CLIENT_KEY_FILE` and `CIDP_CLIENT_KEY_ID`, or `private_key_file`
  (`private_key_file_env`) and `key_id` in a profile. Client credentials and token exchange then send a new signed
  assertion per request, following dp-idp's rules: ES256, RS256 or PS256; `iss` = `sub` = client id;
  `aud` = issuer; a new `jti`; 60-second lifetime. `PrivateKeyJwt` signs. `ClientCredentials` and
  `UpstreamTokenExchange` take one in place of the secret. New commands: `cidp keygen` makes a key pair and prints
  the public JWK to register, and `cidp jwk` prints the JWK of an existing key. The new `keys` extra installs
  `cryptography` (Apache-2.0 OR BSD-3-Clause). Secret-based clients are unchanged.
- Updated the contract from ai-portal-data on 29 Dec 2026. Added `client.alerts` for SQL alerts (VPFDATA-809) and
  `client.environments` for a project's packages, lock and image, with `save_session` for the packages a notebook
  session installed (VPFDATA-648). `client.statements.execute` returns `ExecutedRows`: the same fields as before and
  the engine's `operators`. The model `StatementRows` is gone from the contract.
- Updated the contract from ai-portal-data `3d594738` on 28 Dec 2026. Added `client.charts` (VPFDATA-808),
  `client.dashboards` (VPFDATA-810) and `client.spaces` (VPFDATA-632). Edits take the parent version.
  HTTP 412 now raises `PreconditionFailed`, a subclass of `CIDPError`.
- `client.projects.update` and `cidp projects update` change a project's name, description, Git remote and
  default branch (VPFDATA-1373). Use `git_url=""` in Python or `--remove-remote` on the command line to
  disconnect the remote and keep local commits.

- Contract refreshed from ai-portal-data 409d25ed (20 Dec 2026): adds views interop fields (`representations`,
  `readable_by`, VPFDATA-804), table maintenance & refreshed-table fields (P19, VPFDATA-778), and compute profiles
  (P16, VPFDATA-814; the five `compute_profiles_*` / `workspaces_compute_profiles_*` operations are listed in
  `NOT_IN_SDK` until dedicated SDK methods are added).
- Breaking: contract refreshed from ai-portal-data b501b0b9 (the data service on chameleon-test, 12 Dec 2026), with
  the C11 `_at` renames (VPFDATA-1223, ai-portal-data #1072): for example `LineageJobOut.last_seen` is now
  `last_seen_at`, `first_seen` is `first_seen_at` and `NodeQualityOut.at` is `run_at`; the models no longer
  validated the service's answers. New operations without an SDK method yet, listed in `NOT_IN_SDK`:
  `me_account_get`, `projects_import_dbc` (a raw body for `cidp api`) and `refreshed_tables_*`.
- The `cidp` CLI signs in only as a person (`cidp login`, a browser with PKCE) or as a service principal (client
  credentials). A bare token (`CIDP_TOKEN`, a `token_env` profile) is refused before any call: exit 3,
  `token_not_for_cli`. Such a token cannot be renewed (people's tokens live 5 minutes on CIDP), so a long command
  failed halfway. The SDK still takes `token=` and `CIDP_TOKEN` (ai-portal-data data-cli-signin, CLI-3).
- Contract refreshed: query 1.8, jobs 1.12, projects 1.10 (ai-portal-data data-parameters #1024,
  data-api-consistency C18.5 #1042; no operation added or removed). `statements.execute()`, `explain()` and `export()`
  take `parameters=` for the `:name` markers of the statement (data-parameters PA-2): a mapping of name to value, each
  typed from its Python value (`str`, `int`, `bool`, `Decimal`, `date`, naive `datetime`; `None`, a float, a list or
  an aware `datetime` raise `InvalidParameter` before sending), or full `Given` rows with their `type`, `default` and
  `choices`. `definitions=` takes a saved query's `parameters`, which the mapping fills, a value left out taking its
  default. `statements.submit()` takes none, the API accepts none there. `saved_queries.create()` and `update()` take
  `parameters=`: a `Definition` per marker (name, type, label, choices, default), which `SavedQueryOut` now carries. `jobs.get()` takes `runs=` (how many
  `expand="runs"` lists, 50 by default) and `expand="latest_run"` answers `JobInfo.latest_run`, the newest run that
  has started with its task runs, so the job page is one call (C18.5).
- Five preview operations that came in with contract refreshes are now methods (out of `NOT_IN_SDK`):
  `uploads.from_volume(slug, catalog, schema, volume, path, format)` stages a volume's file as an upload (READ VOLUME;
  copied to the caller's staging area and scanned, then `uploads.load()`; ai-portal-data data-volumes V6);
  `volumes.import_bundle(slug, catalog, source, volumes=, grants=, principals=)` imports a dbx-migrator bundle's
  MANAGED volumes and their read and write grants, never wider, and answers `VolumeImportOut` with what was not
  imported counted by reason (data-volumes V8); `jobs.ledger()` pages through an `auto_ingest` task's files (`state`
  filters), `jobs.ledger_summary()` counts them per state and `jobs.retry_ledger_item()` puts a failed file back to
  `pending` (data-auto-ingest). Each warns `PreviewWarning` once.
- `client.sql_endpoint("trino" | "flight")`: SQE's published Trino or Flight SQL endpoint (`SqlEndpoint`: protocol,
  url, tls, and `auth` with the realm, the public client and its flows, never a token), from `/v1/config`'s
  `sql_endpoints`; `ConfigError` `no_sql_endpoint` when the deployment publishes none. Contract refreshed: system 1.6
  (ai-portal-data data-api-consistency C21, task 3c.1b). The model generator accepts the annotation `examples`. The refresh brings two preview
  operations not wrapped yet (`ingest_uploads_from_volume`, `volumes_import`; named in `NOT_IN_SDK`).
- `storage_locations.permissions()` and `update_permissions(name, grants=[...])`: `data.admin` grants
  `CREATE EXTERNAL VOLUME` on a storage location to a group, as Unity Catalog; a workspace administrator in a granted
  group may then create an external volume over it. Contract refreshed: catalog 1.14 (ai-portal-data data-file-arrival
  FA8, task 2.5b, #974).
- `volumes.stream()` answers a volume file in chunks (`chunk_size`, default 1 MiB), never whole in memory; a refusal
  raises before the first chunk, and closing the iterator ends the download. `volumes.download_to()` streams it into a
  binary file or a local path, and answers the bytes written; a path is written beside it and renamed into place only
  when the download is complete (owner-readable only, as `tempfile` makes it), so a broken download leaves no partial
  file. `volumes.download()` still answers bytes. `cidp volumes get` now streams (ai-portal-data data-cli-coverage
  5.2).
- `volumes.create()` takes `storage_location` and `storage_path` for an external volume over a registered storage
  location's prefix (`data.admin` only; deleting it keeps the files); `VolumeInfo` names `volume_type`,
  `storage_location` and `storage_path`. Contract refreshed: catalog 1.13 (ai-portal-data data-file-arrival FA5, #964).
- `lineage.get` takes `columns="all"` (the edges of every column, not one `column` at a time) and
  `indirect="dataset"` (the table-level join, filter and group by inputs), as the data service's governance 1.27
  allows (ai-portal-data data-dbt-lineage-quality, DL-5 and DL-6).
- `outcome_unknown` (the data service's sql and jobs 1.7, data-outcome-unknown; ai-portal-data issue 758): callers
  can now receive it. It means the write may or may not have happened: check before you repeat it. The SDK raises
  `OutcomeUnknown` (a `CIDPError`, with `code`, `status`, `request_id` and the service's `cause`: `lost_answer`,
  `timeout` or `replica_lost`) for a 504 with that code (and ingest's `load_outcome_unknown`), for a statement that
  ended `FAILED` with it (before: `StatementFailed`), and from `raise_for_outcome(run)` for a job run whose
  `error_code` names it (`wait_run` still returns a run whatever its result). The SDK never sends such a request
  again. `cidp` exits 10 for it (before: 9 for a statement or a `jobs run --wait`, 1 otherwise).
