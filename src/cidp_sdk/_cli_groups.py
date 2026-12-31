"""Databricks-style CLI command groups and catalog/job CRUD (VPFDATA-882).

Registered on ``cidp_sdk.cli.app`` by ``register()``. Every command goes through ``CIDPClient`` via ``cli._run`` as
the signed-in person, never prints a token or secret value, and uses ``cli`` module attributes so test monkeypatches
(``cli.make_client``, ``cli._interactive``) apply uniformly.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shlex
import sys
import tempfile
from pathlib import Path
from typing import Annotated, Any

import typer

from cidp_sdk import config
from cidp_sdk._http import remember
from cidp_sdk.client import CIDPClient
from cidp_sdk.errors import ConfigError, NotFound, PermissionDenied

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_TYPE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_(),\s<>:]*$")

CatalogOpt = Annotated[str | None, typer.Option("--catalog", "-c", help="Default: the workspace's home catalog")]
WaitOpt = Annotated[bool, typer.Option("--wait", help="Wait until the run ends; fail unless it succeeded")]
PollOpt = Annotated[float, typer.Option(help="Seconds between reads while waiting, besides the change stream")]
YesOpt = Annotated[bool, typer.Option("--yes", "-y", help="Do it without asking")]
TargetOpt = Annotated[str | None, typer.Option("--target", "-t", help="A target of databricks.yml or project.yml")]
BranchOpt = Annotated[str | None, typer.Option("--branch", "-b", help="Branch (default: project default branch)")]


def _quote_ident(name: str, label: str = "identifier") -> str:
    if not _IDENT_RE.match(name):
        raise typer.BadParameter(f"invalid {label} {name!r}: use letters, digits and '_'")
    return f'"{name}"'


def _parse_fs_path(raw: str) -> tuple[str, ...] | None:
    """Parse a Databricks-style volume URI into path parts, or None for a local filesystem path.

    Accepted forms:
      - ``dbfs:/Volumes`` / ``/Volumes`` -> ``()``
      - ``dbfs:/Volumes/<catalog>`` -> ``(catalog,)``
      - ``dbfs:/Volumes/<catalog>/<schema>`` -> ``(catalog, schema)``
      - ``dbfs:/Volumes/<catalog>/<schema>/<volume>[/<subpath>]`` -> ``(catalog, schema, volume, subpath)``

    Legacy DBFS paths outside ``/Volumes`` (e.g. ``dbfs:/mnt/...``) raise ``ConfigError`` (exit 3).
    """
    if raw.startswith("dbfs:"):
        rest = raw[len("dbfs:") :]
        if not rest.startswith("/Volumes") or (len(rest) > len("/Volumes") and rest[len("/Volumes")] != "/"):
            raise ConfigError(
                "Only Unity volume paths (dbfs:/Volumes/<catalog>/<schema>/<volume>/... or /Volumes/...) "
                "are supported; CIDP has no legacy DBFS root",
                code="unsupported_fs_path",
            )
    elif raw == "/Volumes" or raw.startswith("/Volumes/"):
        rest = raw
    else:
        return None

    trimmed = rest[len("/Volumes") :].strip("/")
    if not trimmed:
        return ()
    parts = [p for p in trimmed.split("/") if p]
    if any(p in (".", "..") for p in parts):
        raise ConfigError(f"Invalid volume path {raw!r}: '.' and '..' are not allowed", code="invalid_fs_path")
    if len(parts) <= 2:
        return tuple(parts)
    return (parts[0], parts[1], parts[2], "/".join(parts[3:]))


def _require_volume_target(raw: str) -> tuple[str, str, str, str]:
    parsed = _parse_fs_path(raw)
    if parsed is None or len(parsed) != 4:
        raise ConfigError(
            f"Expected a volume path dbfs:/Volumes/<catalog>/<schema>/<volume>[/<path>], got {raw!r}",
            code="invalid_fs_path",
        )
    return parsed


def _resolve_branch(client: CIDPClient, slug: str, project: str, branch: str | None) -> str:
    return branch or client.projects.get(slug, project).default_branch


def register(cli: Any) -> None:
    """Attach the Databricks-style command groups and CRUD commands to ``cli.app``."""
    fs_app = typer.Typer(help="Unity volume files with Databricks-style /Volumes or dbfs:/Volumes paths.",
                         no_args_is_help=True)  # fmt: skip
    secrets_app = typer.Typer(help="Secret scopes and secrets (values are never options and never printed).",
                              no_args_is_help=True)  # fmt: skip
    secret_scopes_app = typer.Typer(help="Workspace secret scopes.", no_args_is_help=True)
    secrets_app.add_typer(secret_scopes_app, name="scopes")
    warehouses_app = typer.Typer(help="SQL query engines and compute profiles (alias: compute).",
                                 no_args_is_help=True)  # fmt: skip
    auth_app = typer.Typer(help="Connection profiles, environment and sign-in status (never prints a token).",
                           no_args_is_help=True)  # fmt: skip
    workspace_app = typer.Typer(help="Project notebooks and files (import, export, ls, delete, mkdirs).",
                                no_args_is_help=True)  # fmt: skip

    for sub, name in (
        (fs_app, "fs"),
        (secrets_app, "secrets"),
        (warehouses_app, "warehouses"),
        (warehouses_app, "compute"),
        (auth_app, "auth"),
        (workspace_app, "workspace"),
    ):
        cli.app.add_typer(sub, name=name)

    # --- fs (Unity volumes with dbfs:/Volumes/... and /Volumes/... paths) ----------------------------------------

    @fs_app.command("ls")
    def fs_ls(
        ctx: typer.Context,
        path: Annotated[str, typer.Argument(help="dbfs:/Volumes[/<catalog>[/<schema>[/<volume>[/<path>]]]]")],
    ) -> None:
        """List catalogs, schemas, volumes or files under a /Volumes or dbfs:/Volumes path."""
        try:
            parts = _parse_fs_path(path)
        except ConfigError as e:
            cli._fail(e)
        if parts is None:
            cli._fail(ConfigError(f"Expected a /Volumes/... or dbfs:/Volumes/... path, got {path!r}",
                                  code="invalid_fs_path"))  # fmt: skip

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            if len(parts) == 0:
                cli.emit(state, cli._models(client.workspace().catalogs()),
                         ["name", "home", "binding", "isolation", "comment"])  # fmt: skip
            elif len(parts) == 1:
                cli.emit(state, cli._models(client.schemas.list(slug, parts[0])), ["full_name"])
            elif len(parts) == 2:
                cli.emit(state, cli._models(client.volumes.list(slug, parts[0], parts[1])),
                         ["full_name", "owner_group", "comment"])  # fmt: skip
            else:
                cat, schema, vol, subpath = parts
                cli.emit(state, cli._models(client.volumes.files(slug, cat, schema, vol, path=subpath or None)),
                         ["name", "kind", "size_bytes", "modified_at", "path"])  # fmt: skip

        cli._run(ctx, work)

    @fs_app.command("cp")
    def fs_cp(
        ctx: typer.Context,
        src: Annotated[str, typer.Argument(help="Local path or dbfs:/Volumes/... path")],
        dst: Annotated[str, typer.Argument(help="Local path or dbfs:/Volumes/... path")],
        overwrite: Annotated[bool, typer.Option("--overwrite", help="Replace an existing destination file")] = False,
    ) -> None:
        """Copy a file between the local filesystem and a Unity volume, or between two volumes (streamed)."""
        try:
            src_v = _parse_fs_path(src)
            dst_v = _parse_fs_path(dst)
        except ConfigError as e:
            cli._fail(e)
        if src_v is None and dst_v is None:
            raise typer.BadParameter("one of SRC or DST must be a /Volumes/... or dbfs:/Volumes/... path")

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            if src_v is None and dst_v is not None:
                # Local -> Volume
                cat, schema, vol, subpath = _require_volume_target(dst)
                local = Path(src)
                if not local.is_file():
                    raise ConfigError(f"Local source file not found: {src}", code="source_not_found")
                target_path = f"{subpath}/{local.name}" if (subpath and dst.endswith("/")) else (subpath or local.name)
                with local.open("rb") as handle:
                    stored = client.volumes.upload(slug, cat, schema, vol, target_path, handle, overwrite=overwrite)
                cli.emit_one(state, cli._plain(stored))
            elif src_v is not None and dst_v is None:
                # Volume -> Local
                cat, schema, vol, subpath = _require_volume_target(src)
                if not subpath:
                    raise ConfigError("Source volume path must name a file, not the volume root",
                                      code="invalid_fs_path")  # fmt: skip
                local = Path(dst)
                if local.is_dir():
                    local = local / Path(subpath).name
                if local.exists() and not overwrite:
                    raise ConfigError(f"Destination exists: {local} (pass --overwrite to replace)", code="file_exists")
                written = client.volumes.download_to(slug, cat, schema, vol, subpath, local)
                cli.err.print(f"Wrote {written} bytes to {local}.", markup=False)
                cli.emit_one(state, {"source": src, "destination": str(local), "size_bytes": written})
            else:
                # Volume -> Volume (streamed through a private temporary file)
                s_cat, s_schema, s_vol, s_sub = _require_volume_target(src)
                d_cat, d_schema, d_vol, d_sub = _require_volume_target(dst)
                if not s_sub:
                    raise ConfigError("Source volume path must name a file, not the volume root",
                                      code="invalid_fs_path")  # fmt: skip
                file_name = Path(s_sub).name
                target_path = f"{d_sub}/{file_name}" if (d_sub and dst.endswith("/")) else (d_sub or file_name)
                fd, tmp = tempfile.mkstemp(prefix=".cidp-fs-cp-")
                os.close(fd)
                try:
                    client.volumes.download_to(slug, s_cat, s_schema, s_vol, s_sub, tmp)
                    with Path(tmp).open("rb") as handle:
                        stored = client.volumes.upload(slug, d_cat, d_schema, d_vol, target_path, handle,
                                                       overwrite=overwrite)  # fmt: skip
                finally:
                    with contextlib.suppress(OSError):
                        os.unlink(tmp)
                cli.emit_one(state, cli._plain(stored))

        cli._run(ctx, work)

    @fs_app.command("rm")
    def fs_rm(
        ctx: typer.Context,
        path: Annotated[str, typer.Argument(help="dbfs:/Volumes/<catalog>/<schema>/<volume>/<path>")],
        recursive: Annotated[bool, typer.Option("--recursive", "-r", help="Delete every file under a folder")] = False,
        yes: YesOpt = False,
    ) -> None:
        """Delete a file (or with -r, all files under a folder) in a Unity volume."""
        try:
            cat, schema, vol, subpath = _require_volume_target(path)
        except ConfigError as e:
            cli._fail(e)
        if not subpath and not recursive:
            cli._fail(ConfigError("Pass a file path inside the volume, or --recursive to clear a folder",
                                  code="invalid_fs_path"))  # fmt: skip

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            cli._confirm(f"Remove {path}", yes)
            if not recursive:
                client.volumes.delete_file(slug, cat, schema, vol, subpath)
                cli.emit_one(state, {"path": path, "deleted": 1})
                return
            deleted = 0
            stack = [subpath or None]
            files_to_delete: list[str] = []
            while stack:
                prefix = stack.pop()
                for entry in client.volumes.files(slug, cat, schema, vol, path=prefix):
                    if entry.kind == "directory":
                        stack.append(entry.path.rstrip("/"))
                    else:
                        files_to_delete.append(entry.path)
            for file_path in files_to_delete:
                client.volumes.delete_file(slug, cat, schema, vol, file_path)
                deleted += 1
            cli.emit_one(state, {"path": path, "deleted": deleted})

        cli._run(ctx, work)

    @fs_app.command("mkdir")
    def fs_mkdir(
        ctx: typer.Context,
        path: Annotated[str, typer.Argument(help="dbfs:/Volumes/<catalog>/<schema>/<volume>/<folder>")],
    ) -> None:
        """Check write access for a virtual folder in a Unity volume (object storage creates folders on upload)."""
        try:
            cat, schema, vol, subpath = _require_volume_target(path)
        except ConfigError as e:
            cli._fail(e)
        if not subpath:
            cli._fail(ConfigError("Give a folder path inside the volume", code="invalid_fs_path"))

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            explanation = client.volumes.explain(slug, cat, schema, vol, need="WRITE VOLUME")
            if not explanation.allowed:
                raise PermissionDenied(
                    explanation.summary or f"You do not hold WRITE VOLUME on {cat}.{schema}.{vol}",
                    code="forbidden",
                )
            cli.err.print(
                f"Volume folders are virtual in object storage; {path} is ready once a file is uploaded.",
                markup=False,
            )
            cli.emit_one(state, {"path": path, "status": "virtual"})

        cli._run(ctx, work)

    # --- bundle run (extend existing bundle group) ---------------------------------------------------------------

    @cli.bundle_app.command("run")
    def bundle_run(
        ctx: typer.Context,
        project: str,
        job: str,
        target: TargetOpt = None,
        param: Annotated[list[str] | None, typer.Option("--param", "-P", help="key=value (repeatable)")] = None,
        wait: WaitOpt = False,
        poll: PollOpt = 5.0,
    ) -> None:
        """Run a deployed job of the project's bundle now (as `databricks bundle run`)."""
        params = cli._parameters(param or [])

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            if target is not None:
                dep = client.jobs.deployment(slug, project)
                if dep.target and dep.target != target:
                    raise ConfigError(
                        f"Project {project} is deployed to target {dep.target!r}, not {target!r}; "
                        f"run `cidp bundle deploy {project} --target {target}` first",
                        code="target_mismatch",
                    )
            run = client.jobs.run_now(slug, project, job, job_parameters=params or None)
            cli._job_run_done(client, state, slug, project, job, run, wait, poll)

        cli._run(ctx, work)

    # --- secrets (scopes, list, put, delete; values are never options and never printed) -------------------------

    @secret_scopes_app.command("list")
    def secrets_scopes_list(ctx: typer.Context) -> None:
        """Secret scopes in the workspace."""
        cli._run(
            ctx,
            lambda client, state: cli.emit(
                state,
                cli._models(client.secret_scopes.list(client.workspace().slug)),
                ["name", "kind", "owner_group", "secrets", "source"],
            ),
        )

    @secret_scopes_app.command("create")
    def secrets_scopes_create(
        ctx: typer.Context,
        name: str,
        owner_group: Annotated[str | None, typer.Option(help="The group that owns the scope")] = None,
    ) -> None:
        """Create a secret scope in the workspace."""
        cli._run(
            ctx,
            lambda client, state: cli.emit_one(
                state, cli._plain(client.secret_scopes.create(client.workspace().slug, name, owner_group=owner_group))
            ),
        )

    @secret_scopes_app.command("delete")
    def secrets_scopes_delete(ctx: typer.Context, scope: str, yes: YesOpt = False) -> None:
        """Delete a secret scope and its secrets (asks first, or --yes)."""

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            cli._confirm(f"Delete secret scope {scope} in {slug} and its secrets", yes)
            client.secret_scopes.delete(slug, scope, confirm=scope)
            cli.err.print(f"Deleted secret scope {scope}.", markup=False)

        cli._run(ctx, work)

    @secrets_app.command("list")
    def secrets_list(
        ctx: typer.Context,
        scope: Annotated[str | None, typer.Argument(help="Workspace scope name (omit for personal secrets)")] = None,
    ) -> None:
        """List secret keys (metadata only; values are never returned or printed)."""

        def work(client: CIDPClient, state: Any) -> None:
            items = client.secret_scopes.secrets(client.workspace().slug, scope) if scope else client.me.secrets()
            cli.emit(state, cli._models(items), ["key", "version", "kind", "updated_at", "updated_by"])

        cli._run(ctx, work)

    @secrets_app.command("put")
    def secrets_put(
        ctx: typer.Context,
        key: str,
        scope: Annotated[str | None, typer.Option("--scope", "-s", help="Workspace scope (omit for personal)")] = None,
        from_file: Annotated[
            Path | None,
            typer.Option("--from-file", "-f", help="Read secret value from file ('-' for stdin); never a CLI arg"),
        ] = None,
    ) -> None:
        """Store a secret value from stdin, --from-file, or a hidden prompt (never as a CLI option; never printed)."""
        if from_file is not None:
            raw = sys.stdin.read() if str(from_file) == "-" else from_file.read_text()
            value = raw.removesuffix("\n").removesuffix("\r")
        elif not cli._interactive():
            value = sys.stdin.read().removesuffix("\n").removesuffix("\r")
        else:
            value = typer.prompt(f"Secret value for {key}", hide_input=True, err=True)
        if not value:
            raise typer.BadParameter("secret value is empty")
        remember(value)

        def work(client: CIDPClient, state: Any) -> None:
            stored = (
                client.secret_scopes.put_secret(client.workspace().slug, scope, key, value)
                if scope
                else client.me.put_secret(key, value)
            )
            cli.emit_one(state, cli._plain(stored))

        cli._run(ctx, work)

    @secrets_app.command("delete")
    def secrets_delete(
        ctx: typer.Context,
        key: str,
        scope: Annotated[str | None, typer.Option("--scope", "-s", help="Workspace scope (omit for personal)")] = None,
        yes: YesOpt = False,
    ) -> None:
        """Delete a secret (asks first, or --yes)."""

        def work(client: CIDPClient, state: Any) -> None:
            where = f"scope {scope}" if scope else "personal secrets"
            cli._confirm(f"Delete secret {key} from {where}", yes)
            if scope:
                client.secret_scopes.delete_secret(client.workspace().slug, scope, key)
            else:
                client.me.delete_secret(key)
            cli.err.print(f"Deleted secret {key}.", markup=False)

        cli._run(ctx, work)

    # --- warehouses / compute (VPFDATA-814) ----------------------------------------------------------------------

    @warehouses_app.command("list")
    def warehouses_list(
        ctx: typer.Context,
        all_profiles: Annotated[bool, typer.Option("--all", help="All deployment compute profiles (data.admin)")] = False,
    ) -> None:
        """Compute profiles bound to the workspace (or with --all, every profile on the deployment)."""

        def work(client: CIDPClient, state: Any) -> None:
            if all_profiles:
                result = client.compute_profiles.list()
                cli.emit(
                    state,
                    cli._models(result.profiles),
                    ["name", "label", "size", "state", "controlled", "idle_minutes", "max_running"],
                )
            else:
                result = client.compute_profiles.workspace(client.workspace().slug)
                cli.emit(state, cli._models(result.profiles), ["name", "label", "size", "state", "default"])

        cli._run(ctx, work)

    @warehouses_app.command("get")
    def warehouses_get(
        ctx: typer.Context,
        name: str,
        all_profiles: Annotated[bool, typer.Option("--all", help="Look up in all deployment profiles")] = False,
    ) -> None:
        """Show one compute profile."""

        def work(client: CIDPClient, state: Any) -> None:
            profiles = (
                client.compute_profiles.list().profiles
                if all_profiles
                else client.compute_profiles.workspace(client.workspace().slug).profiles
            )
            found = next((p for p in profiles if p.name == name), None)
            if found is None:
                raise NotFound(f"Compute profile {name!r} not found", code="not_found")
            cli.emit_one(state, cli._plain(found))

        cli._run(ctx, work)

    @warehouses_app.command("start")
    def warehouses_start(ctx: typer.Context, name: str) -> None:
        """Start a stopped compute profile."""
        cli._run(ctx, lambda client, state: cli.emit_one(state, cli._plain(client.compute_profiles.start(name))))

    @warehouses_app.command("stop")
    def warehouses_stop(ctx: typer.Context, name: str) -> None:
        """Stop a running compute profile."""
        cli._run(ctx, lambda client, state: cli.emit_one(state, cli._plain(client.compute_profiles.stop(name))))

    @warehouses_app.command("bind")
    def warehouses_bind(
        ctx: typer.Context,
        profiles: Annotated[list[str], typer.Argument(help="Compute profile names to bind to the workspace")],
        default: Annotated[str, typer.Option("--default", help="Default compute profile for the workspace")],
    ) -> None:
        """Bind compute profiles to the workspace and set the default."""
        cli._run(
            ctx,
            lambda client, state: cli.emit_one(
                state, cli._plain(client.compute_profiles.bind(client.workspace().slug, profiles, default))
            ),
        )

    @warehouses_app.command("engines")
    def warehouses_engines(ctx: typer.Context) -> None:
        """SQL query engines published by the deployment (GET /v1/query-engines)."""

        def work(client: CIDPClient, state: Any) -> None:
            engines = client.query_engines.list()
            if state.output in (cli.Output.table, cli.Output.text):
                rows = [{"id": e.id, "available": e.available, "state": e.state, "default": e.id == engines.default}
                        for e in engines.items]  # fmt: skip
                cli.emit(state, rows, ["id", "available", "state", "default"])
            else:
                cli.emit_one(state, cli._plain(engines))

        cli._run(ctx, work)

    # --- auth (profiles, env, describe, token, login, logout) ----------------------------------------------------

    @auth_app.command("profiles")
    def auth_profiles(ctx: typer.Context) -> None:
        """Profiles in ~/.cidp/connections.toml (CIDP_CONFIG_FILE). Never prints secrets."""
        try:
            path = config.config_file(os.environ)
            data = config.load_profiles(path)
        except Exception as e:
            if isinstance(e, ConfigError):
                cli._fail(e)
            raise
        default_name = str(data.get("default_connection_name") or "default")
        rows = []
        for name, section in data.items():
            if not isinstance(section, dict):
                continue
            rows.append(
                {
                    "name": name,
                    "default": name == default_name,
                    "host": section.get("host"),
                    "auth": section.get("auth", "browser"),
                    "workspace": section.get("workspace"),
                    "client_id": section.get("client_id"),
                }
            )
        cli.emit(ctx.obj, rows, ["name", "default", "host", "auth", "workspace", "client_id"])

    @auth_app.command("env")
    def auth_env(ctx: typer.Context) -> None:
        """Print non-secret CIDP_* environment variables for the resolved connection (never tokens or secrets)."""
        state = ctx.obj
        try:
            conn = config.resolve(profile=state.profile, host=state.host, workspace=state.workspace)
            cli.signs_in(conn)
        except ConfigError as e:
            cli._fail(e)
        env_vars: dict[str, str] = {"CIDP_HOST": conn.host}
        if conn.profile:
            env_vars["CIDP_PROFILE"] = conn.profile
        if conn.workspace:
            env_vars["CIDP_WORKSPACE"] = conn.workspace
        if conn.client_id:
            env_vars["CIDP_CLIENT_ID"] = conn.client_id
        if conn.upstream_idp:
            env_vars["CIDP_UPSTREAM_IDP"] = conn.upstream_idp
        if conn.private_key_file:  # the path and the kid only, never the key
            env_vars["CIDP_CLIENT_KEY_FILE"] = conn.private_key_file
        if conn.key_id:
            env_vars["CIDP_CLIENT_KEY_ID"] = conn.key_id
        if state.output in (cli.Output.json, cli.Output.jsonl):
            cli.out.print(json.dumps({"env": env_vars}, indent=None if state.output is cli.Output.jsonl else 2),
                          markup=False)  # fmt: skip
        elif state.output is cli.Output.csv:
            cli.emit(state, [{"name": k, "value": v} for k, v in env_vars.items()], ["name", "value"])
        else:
            for k, v in env_vars.items():
                cli.out.print(f"export {k}={shlex.quote(v)}", markup=False)

    @auth_app.command("describe")
    def auth_describe(ctx: typer.Context) -> None:
        """Describe the active connection and signed-in identity (GET /v1/me). Never prints a token."""

        def work(client: CIDPClient, state: Any) -> None:
            me = cli._plain(client.me.get())
            c = client.connection
            record = {
                "host": c.host,
                "profile": c.profile,
                "auth": c.auth,
                "workspace": c.workspace,
                "issuer": client.config.issuer,
                "client_id": c.client_id or client.config.client_id,
                **me,
            }
            cli.emit_one(state, record)

        cli._run(ctx, work)

    @auth_app.command("token")
    def auth_token(ctx: typer.Context) -> None:
        """Refused by design (CLI-2): cidp never prints bearer tokens to stdout."""
        cli._fail(
            ConfigError(
                "cidp never prints bearer tokens on stdout (CLI-2). Use `cidp auth env` for non-secret settings, "
                "`cidp api` for direct API calls, or `CIDPClient` in Python",
                code="token_not_printed",
            )
        )

    @auth_app.command("login")
    def auth_login(
        ctx: typer.Context,
        device: Annotated[bool, typer.Option("--device", help="Sign in with a device code (RFC 8628)")] = False,
        exchange: Annotated[bool, typer.Option("--exchange", help="Verify upstream JWT exchange (RFC 8693)")] = False,
    ) -> None:
        """Alias for `cidp login`."""
        cli.login(ctx, device=device, exchange=exchange)

    @auth_app.command("logout")
    def auth_logout(ctx: typer.Context) -> None:
        """Alias for `cidp logout`."""
        cli.logout(ctx)

    # --- workspace (project notebooks and files: ls, import, export, delete, mkdirs) -----------------------------

    @workspace_app.command("ls")
    def workspace_ls(
        ctx: typer.Context,
        project: str,
        prefix: Annotated[str | None, typer.Argument(help="Filter files under this folder prefix")] = None,
        branch: BranchOpt = None,
    ) -> None:
        """List notebooks and files in a project branch."""

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            on = _resolve_branch(client, slug, project, branch)
            entries = client.projects.files(slug, project, on)
            if prefix:
                norm = prefix.strip("/")
                entries = [e for e in entries if e.path == norm or e.path.startswith(f"{norm}/")]
            cli.emit(state, cli._models(entries), ["path", "size", "state", "kinds", "sha"])

        cli._run(ctx, work)

    @workspace_app.command("export")
    def workspace_export(
        ctx: typer.Context,
        project: str,
        path: Annotated[str, typer.Argument(help="File or notebook path inside the project")],
        local_file: Annotated[Path | None, typer.Argument(help="Write here (omit or '-' for stdout)")] = None,
        branch: BranchOpt = None,
        overwrite: Annotated[bool, typer.Option("--overwrite", help="Replace an existing local file")] = False,
    ) -> None:
        """Export a notebook or file from a project branch to a local file or stdout."""

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            on = _resolve_branch(client, slug, project, branch)
            entry = client.projects.read_file(slug, project, on, path)
            if entry.content is None:
                raise ConfigError(f"File {path!r} has no inline text content (binary or too large)",
                                  code="file_not_inline")  # fmt: skip
            if local_file is None or str(local_file) == "-":
                sys.stdout.write(entry.content)
                sys.stdout.flush()
                return
            if local_file.exists() and not overwrite:
                raise ConfigError(f"Destination exists: {local_file} (pass --overwrite to replace)", code="file_exists")
            local_file.parent.mkdir(parents=True, exist_ok=True)
            local_file.write_text(entry.content, encoding="utf-8")
            cli.err.print(f"Exported {path} to {local_file}.", markup=False)

        cli._run(ctx, work)

    @workspace_app.command("import")
    def workspace_import(
        ctx: typer.Context,
        project: str,
        local_file: Annotated[Path, typer.Argument(help="Local file ('-' for stdin)")],
        path: Annotated[str, typer.Argument(help="Target path inside the project")],
        branch: BranchOpt = None,
        commit_message: Annotated[str | None, typer.Option("--commit", "-m", help="Also commit and push")] = None,
    ) -> None:
        """Import a local notebook or file into a project branch (and optionally commit it)."""
        if str(local_file) == "-":
            content = sys.stdin.read()
        else:
            if not local_file.is_file():
                cli._fail(ConfigError(f"Local file not found: {local_file}", code="source_not_found"))
            content = local_file.read_text(encoding="utf-8")

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            on = _resolve_branch(client, slug, project, branch)
            saved = client.projects.save_file(slug, project, on, path, content)
            result: dict[str, Any] = cli._plain(saved)
            result.pop("content", None)
            if commit_message is not None:
                committed = client.projects.commit(slug, project, on, commit_message)
                result["commit"] = cli._plain(committed)
            cli.emit_one(state, result)

        cli._run(ctx, work)

    @workspace_app.command("delete")
    def workspace_delete(
        ctx: typer.Context,
        project: str,
        path: Annotated[str, typer.Argument(help="File or notebook path inside the project")],
        branch: BranchOpt = None,
        yes: YesOpt = False,
    ) -> None:
        """Delete a file from a project branch (asks first, or --yes)."""

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            on = _resolve_branch(client, slug, project, branch)
            cli._confirm(f"Delete {path} on {project} ({on})", yes)
            client.projects.delete_file(slug, project, on, path)
            cli.err.print(f"Deleted {path}.", markup=False)

        cli._run(ctx, work)

    @workspace_app.command("mkdirs")
    def workspace_mkdirs(
        ctx: typer.Context,
        project: str,
        path: Annotated[str, typer.Argument(help="Folder path to create inside the project")],
        branch: BranchOpt = None,
    ) -> None:
        """Create a folder inside a Git-backed project by placing a .gitkeep placeholder file."""
        clean = path.strip("/")
        if not clean or any(p in (".", "..") for p in clean.split("/")):
            raise typer.BadParameter(f"invalid folder path {path!r}")
        marker = f"{clean}/.gitkeep"

        def work(client: CIDPClient, state: Any) -> None:
            slug = client.workspace().slug
            on = _resolve_branch(client, slug, project, branch)
            saved = client.projects.save_file(slug, project, on, marker, "")
            result = cli._plain(saved)
            result.pop("content", None)
            cli.emit_one(state, result)

        cli._run(ctx, work)

    # --- catalogs CRUD (extend existing catalogs_app) ------------------------------------------------------------

    @cli.catalogs_app.command("get")
    def catalogs_get(ctx: typer.Context, name: str) -> None:
        """Show one catalog."""
        cli._run(ctx, lambda client, state: cli.emit_one(state, cli._plain(client.catalogs.get(name))))

    @cli.catalogs_app.command("create")
    def catalogs_create(
        ctx: typer.Context,
        name: str,
        owner_group: Annotated[str | None, typer.Option("--owner-group", help="Owner group (metastore catalog)")] = None,
        isolation: Annotated[str | None, typer.Option("--isolation", help="open or isolated")] = None,
        comment: Annotated[str | None, typer.Option("--comment", help="Catalog description")] = None,
        storage_location: Annotated[str | None, typer.Option("--storage-location", help="Storage location name")] = None,
        in_workspace: Annotated[
            bool,
            typer.Option("--in-workspace", help="Create isolated and bound read-write in the current workspace"),
        ] = False,
    ) -> None:
        """Create a catalog (workspace-bound with --in-workspace, or metastore-level with --owner-group)."""
        if not in_workspace and not owner_group:
            raise typer.BadParameter("give --owner-group for a metastore catalog, or --in-workspace")

        def work(client: CIDPClient, state: Any) -> None:
            if in_workspace:
                created = client.workspaces.create_catalog(
                    client.workspace().slug,
                    name,
                    comment=comment,
                    storage_location=storage_location,
                    owner_group=owner_group,
                )
            else:
                assert owner_group is not None
                created = client.catalogs.create(
                    name,
                    owner_group,
                    isolation=isolation or "open",
                    comment=comment,
                    storage_location=storage_location,
                )
            cli.emit_one(state, cli._plain(created))

        cli._run(ctx, work)

    @cli.catalogs_app.command("update")
    def catalogs_update(
        ctx: typer.Context,
        name: str,
        isolation: Annotated[str | None, typer.Option("--isolation", help="open or isolated")] = None,
        comment: Annotated[str | None, typer.Option("--comment", help="New description")] = None,
    ) -> None:
        """Update a catalog's isolation mode or comment."""
        if isolation is None and comment is None:
            raise typer.BadParameter("give at least one of --isolation or --comment")
        cli._run(
            ctx,
            lambda client, state: cli.emit_one(
                state, cli._plain(client.catalogs.update(name, isolation=isolation, comment=comment))
            ),
        )

    @cli.catalogs_app.command("delete")
    def catalogs_delete(ctx: typer.Context, name: str, yes: YesOpt = False) -> None:
        """Delete an empty catalog (asks first, or --yes)."""

        def work(client: CIDPClient, state: Any) -> None:
            cli._confirm(f"Delete catalog {name}", yes)
            client.catalogs.delete(name)
            cli.err.print(f"Deleted catalog {name}.", markup=False)

        cli._run(ctx, work)

    # --- schemas CRUD (extend existing schemas_app) --------------------------------------------------------------

    @cli.schemas_app.command("get")
    def schemas_get(ctx: typer.Context, schema: str, catalog: CatalogOpt = None) -> None:
        """Show one schema."""

        def work(client: CIDPClient, state: Any) -> None:
            slug, cat = cli._catalog(client, catalog)
            cli.emit_one(state, cli._plain(client.schemas.get(slug, cat, schema)))

        cli._run(ctx, work)

    @cli.schemas_app.command("create")
    def schemas_create(
        ctx: typer.Context,
        schema: str,
        catalog: CatalogOpt = None,
        location_name: Annotated[str | None, typer.Option("--location-name", help="Registered storage location")] = None,
    ) -> None:
        """Create a schema in a catalog."""

        def work(client: CIDPClient, state: Any) -> None:
            slug, cat = cli._catalog(client, catalog)
            cli.emit_one(state, cli._plain(client.schemas.create(slug, cat, schema, location_name=location_name)))

        cli._run(ctx, work)

    @cli.schemas_app.command("delete")
    def schemas_delete(
        ctx: typer.Context,
        schema: str,
        catalog: CatalogOpt = None,
        force: Annotated[bool, typer.Option("--force", help="Drop a non-empty schema (sends confirm=schema)")] = False,
        yes: YesOpt = False,
    ) -> None:
        """Delete a schema (asks first, or --yes)."""

        def work(client: CIDPClient, state: Any) -> None:
            slug, cat = cli._catalog(client, catalog)
            cli._confirm(f"Delete schema {cat}.{schema}", yes)
            client.schemas.delete(slug, cat, schema, confirm=schema if force else None)
            cli.err.print(f"Deleted schema {cat}.{schema}.", markup=False)

        cli._run(ctx, work)

    # --- tables CRUD (extend existing tables_app) ----------------------------------------------------------------

    @cli.tables_app.command("create")
    def tables_create(
        ctx: typer.Context,
        name: Annotated[str, typer.Argument(help="schema.table")],
        catalog: CatalogOpt = None,
        column: Annotated[list[str] | None, typer.Option("--column", help="name:type (repeatable)")] = None,
        as_select: Annotated[str | None, typer.Option("--as-select", help="Create table from a SELECT query")] = None,
        engine: Annotated[str, typer.Option(help="sqe or spark")] = "sqe",
    ) -> None:
        """Create a table via SQL (either --column name:type ... or --as-select SELECT ...)."""
        schema, table = cli._split(name)
        if bool(column) == bool(as_select):
            raise typer.BadParameter("give either --column name:type (repeatable) or --as-select, not both")
        col_defs: list[str] = []
        for spec in column or []:
            col_name, sep, col_type = spec.partition(":")
            if not sep or not col_name or not col_type.strip() or not _TYPE_RE.match(col_type.strip()):
                raise typer.BadParameter(f"{spec!r}: give name:type (e.g. id:bigint)", param_hint="--column")
            col_defs.append(f"{_quote_ident(col_name, 'column')} {col_type.strip()}")

        def work(client: CIDPClient, state: Any) -> None:
            slug, cat = cli._catalog(client, catalog)
            fqn = f"{_quote_ident(cat, 'catalog')}.{_quote_ident(schema, 'schema')}.{_quote_ident(table, 'table')}"
            stmt = f"CREATE TABLE {fqn} AS {as_select}" if as_select else f"CREATE TABLE {fqn} ({', '.join(col_defs)})"
            session = client.workspace(slug).session(engine=engine, catalog=cat, schema=schema)
            session.sql(stmt).wait()
            cli.emit_one(state, {"full_name": f"{cat}.{schema}.{table}", "status": "created"})

        cli._run(ctx, work)

    @cli.tables_app.command("update")
    def tables_update(
        ctx: typer.Context,
        name: Annotated[str, typer.Argument(help="schema.table")],
        catalog: CatalogOpt = None,
        classification: Annotated[str | None, typer.Option("--classification", help="Table classification level")] = None,
        column_classification: Annotated[
            list[str] | None,
            typer.Option("--column-classification", help="column=level (repeatable)"),
        ] = None,
    ) -> None:
        """Update a table's classification or column classifications."""
        schema, table = cli._split(name)
        if classification is None and not column_classification:
            raise typer.BadParameter("give at least one of --classification or --column-classification")
        cols = cli._parameters(column_classification or [], "--column-classification") or None

        def work(client: CIDPClient, state: Any) -> None:
            slug, cat = cli._catalog(client, catalog)
            info = client.tables.classify(slug, cat, schema, table, level=classification, columns=cols)
            cli.emit_one(state, cli._plain(info))

        cli._run(ctx, work)

    @cli.tables_app.command("delete")
    def tables_delete(
        ctx: typer.Context,
        name: Annotated[str, typer.Argument(help="schema.table")],
        catalog: CatalogOpt = None,
        if_exists: Annotated[bool, typer.Option("--if-exists", help="Do not fail if the table is absent")] = False,
        engine: Annotated[str, typer.Option(help="sqe or spark")] = "sqe",
        yes: YesOpt = False,
    ) -> None:
        """Drop a table via SQL as you (asks first, or --yes)."""
        schema, table = cli._split(name)

        def work(client: CIDPClient, state: Any) -> None:
            slug, cat = cli._catalog(client, catalog)
            cli._confirm(f"Drop table {cat}.{schema}.{table}", yes)
            fqn = f"{_quote_ident(cat, 'catalog')}.{_quote_ident(schema, 'schema')}.{_quote_ident(table, 'table')}"
            stmt = f"DROP TABLE {'IF EXISTS ' if if_exists else ''}{fqn}"
            session = client.workspace(slug).session(engine=engine, catalog=cat, schema=schema)
            session.sql(stmt).wait()
            cli.err.print(f"Dropped table {cat}.{schema}.{table}.", markup=False)

        cli._run(ctx, work)

    # --- jobs get & update (extend existing jobs_app) ------------------------------------------------------------

    @cli.jobs_app.command("get")
    def jobs_get(
        ctx: typer.Context,
        project: str,
        job: str,
        expand: Annotated[
            str | None,
            typer.Option("--expand", help="Comma-separated: task_graph,stats,definition,runs,latest_run"),
        ] = None,
    ) -> None:
        """Show one deployed job."""
        cli._run(
            ctx,
            lambda client, state: cli.emit_one(
                state, cli._plain(client.jobs.get(client.workspace().slug, project, job, expand=expand))
            ),
        )

    @cli.jobs_app.command("update")
    def jobs_update(
        ctx: typer.Context,
        project: str,
        job: str,
        enabled: Annotated[bool, typer.Option("--enabled/--disabled", help="Enable or pause the job's schedule")],
    ) -> None:
        """Enable or pause a deployed job's schedule and triggers."""
        cli._run(
            ctx,
            lambda client, state: cli.emit_one(
                state, cli._plain(client.jobs.update(client.workspace().slug, project, job, enabled=enabled))
            ),
        )
