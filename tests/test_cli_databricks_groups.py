"""VPFDATA-882: Databricks-style command groups, catalog/job CRUD, and common flags on a fake v1 deployment."""

from __future__ import annotations

import json

import httpx
import pytest
from typer.testing import CliRunner

from cidp_sdk import CIDPClient, cli

HOST = "https://portal.example.org"
V1 = "/api/data/v1"
TOKEN = "eyJ.cli-databricks-groups-token.sig"
SECRET_VALUE = "super-sensitive-secret-value-998877"
NOW = "2026-12-26T10:00:00Z"

CONFIG = {
    "api_version": "1",
    "service_version": "0.2.0",
    "issuer": "https://sso.example.org/realms/portal",
    "client_id": "portal-data-cli",
    "audience": "portal-data",
    "polaris_uri": None,
    "polaris_realm": "portal",
    "object_store_uri": None,
    "object_store_path_style": True,
    "capabilities": ["statements"],
}
WORKSPACE = {
    "slug": "sales",
    "display_name": "Sales",
    "home_catalog": "sales",
    "default_schema": "default",
    "status": "active",
    "viewer_groups": ["analysts"],
    "admin_group": "sales-admins",
    "allowed_actions": ["data.view"],
}
PROJECT = {
    "id": "p1",
    "slug": "etl",
    "name": "ETL",
    "description": "",
    "git_url": None,
    "default_branch": "main",
    "owner_group": "engineers",
    "privileges": ["CAN_MANAGE"],
    "personal": False,
    "created_at": NOW,
    "branches": [],
}
CATALOG = {
    "name": "finance",
    "isolation": "isolated",
    "comment": "Finance data",
    "owner_group": "fin-admins",
    "home_workspace": None,
    "location": None,
    "storage_location": None,
    "bindings": [],
}
WS_CATALOG = {
    "name": "sales",
    "home": True,
    "binding": "read_write",
    "isolation": "isolated",
    "comment": None,
}
SCHEMA = {
    "name": "raw",
    "catalog_name": "sales",
    "full_name": "sales.raw",
    "location_name": None,
    "storage_root": None,
}
TABLE = {
    "name": "orders",
    "catalog_name": "sales",
    "schema_name": "raw",
    "full_name": "sales.raw.orders",
    "table_type": "TABLE",
    "storage_location": None,
    "format_version": 2,
    "partition_fields": [],
    "current_snapshot_id": 1,
    "classification": "confidential",
    "columns": [{"name": "id", "type_text": "bigint", "nullable": True, "comment": None, "classification": "pii"}],
}
VOLUME = {
    "volume_id": "v1",
    "name": "landing",
    "catalog_name": "sales",
    "schema_name": "raw",
    "full_name": "sales.raw.landing",
    "comment": None,
    "owner_group": "engineers",
    "privileges": ["READ", "WRITE"],
    "read_only": False,
    "created_at": NOW,
    "created_by": "robin",
}
SCOPE = {
    "id": "sc1",
    "name": "app",
    "kind": "workspace",
    "owner_group": "engineers",
    "privileges": ["MANAGE"],
    "secrets": 1,
    "created_at": NOW,
    "created_by": "robin",
    "source": "openbao",
}
SECRET_META = {
    "key": "API_KEY",
    "version": 2,
    "kind": "workspace",
    "meta": {},
    "updated_at": NOW,
    "updated_by": "robin",
    "last_used_at": None,
}
PROFILE_INFO = {"name": "small", "label": "Small SQL", "size": "small", "state": "running", "default": True}
PROFILE_ADMIN = {
    "name": "small",
    "label": "Small SQL",
    "size": "small",
    "state": "running",
    "controlled": True,
    "idle_minutes": 15,
    "max_running": 2,
    "workspaces": ["sales"],
    "default_of": ["sales"],
}
JOB = {
    "name": "nightly",
    "description": "Nightly ETL",
    "run_as": "owner",
    "owner": "robin",
    "deployed": True,
    "enabled": True,
    "disabled_reason": None,
    "schedule": "0 2 * * *",
    "timezone": "UTC",
    "triggers": [],
    "tasks": 2,
    "next_fire_at": NOW,
    "last_run": None,
}
JOB_RUN = {
    "run_id": "jr1",
    "number": 4,
    "trigger": "manual",
    "status": "succeeded",
    "commit_sha": "abc",
    "run_as": "owner",
    "started_by": "robin",
    "job_parameters": {"day": "mon"},
    "error": None,
    "created_at": NOW,
    "started_at": NOW,
    "finished_at": NOW,
    "tasks": None,
}
FILE_OUT = {
    "path": "notebooks/demo.py",
    "branch": "main",
    "sha": "sha1",
    "state": "modified",
    "binary": False,
    "large": False,
    "content": "# Databricks notebook source\nprint('hi')\n",
    "kinds": ["notebook"],
    "editor": "code",
    "updated_by": "robin",
    "updated_at": NOW,
}


class Deployment:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict[str, str]]] = []
        self.bodies: list[bytes] = []
        self.allow_write_volume = True
        self.deployed_target: str | None = "dev"

    def __call__(self, request: httpx.Request) -> httpx.Response:  # noqa: C901, PLR0911, PLR0912
        path = request.url.path.removeprefix(V1)
        q = dict(request.url.params)
        if path == "/config":
            return httpx.Response(200, json=CONFIG)
        self.calls.append((request.method, path, q))
        body = request.read()
        self.bodies.append(body)

        match (request.method, path):
            case ("GET", "/me"):
                return httpx.Response(
                    200,
                    json={
                        "username": "robin",
                        "email": "robin@example.org",
                        "groups": ["engineers"],
                        "permissions": ["data.view"],
                        "mode": "user",
                    },
                )
            case ("GET", "/workspaces/sales"):
                return httpx.Response(200, json=WORKSPACE)
            case ("GET", "/workspaces/sales/catalogs"):
                return httpx.Response(200, json={"items": [WS_CATALOG], "next_cursor": None})
            case ("POST", "/workspaces/sales/catalogs"):
                return httpx.Response(201, json=WS_CATALOG)
            case ("GET", "/catalogs/finance"):
                return httpx.Response(200, json=CATALOG)
            case ("POST", "/catalogs"):
                return httpx.Response(201, json=CATALOG)
            case ("PATCH", "/catalogs/finance"):
                return httpx.Response(200, json={**CATALOG, "comment": "Updated"})
            case ("DELETE", "/catalogs/finance"):
                return httpx.Response(204)
            case ("GET", "/workspaces/sales/catalogs/sales/schemas"):
                return httpx.Response(200, json={"items": [SCHEMA], "next_cursor": None})
            case ("GET", "/workspaces/sales/catalogs/sales/schemas/raw"):
                return httpx.Response(200, json=SCHEMA)
            case ("POST", "/workspaces/sales/catalogs/sales/schemas"):
                return httpx.Response(201, json=SCHEMA)
            case ("DELETE", "/workspaces/sales/catalogs/sales/schemas/raw"):
                return httpx.Response(204)
            case ("PUT", "/workspaces/sales/catalogs/sales/schemas/raw/tables/orders/classification"):
                return httpx.Response(200, json=TABLE)
            case ("POST", "/workspaces/sales/statements"):
                return httpx.Response(
                    200,
                    json={
                        "id": "st1",
                        "state": "SUCCEEDED",
                        "engine": "sqe",
                        "catalog": "sales",
                        "schema": "raw",
                        "submitted_at": NOW,
                        "manifest": {"columns": [], "row_count": 0, "page_count": 0, "byte_count": 0, "truncated": False},
                        "result": {"row_offset": 0, "row_count": 0, "rows": []},
                    },
                )
            # Volumes / fs
            case ("GET", "/workspaces/sales/catalogs/sales/schemas/raw/volumes"):
                return httpx.Response(200, json={"items": [VOLUME]})
            case ("GET", "/workspaces/sales/catalogs/sales/schemas/raw/volumes/landing/files"):
                if q.get("path") == "dir":
                    return httpx.Response(
                        200,
                        json={
                            "items": [
                                {
                                    "name": "sub",
                                    "path": "dir/sub",
                                    "kind": "directory",
                                    "size_bytes": None,
                                    "modified_at": None,
                                },
                                {
                                    "name": "a.csv",
                                    "path": "dir/a.csv",
                                    "kind": "file",
                                    "size_bytes": 4,
                                    "modified_at": NOW,
                                },
                            ]
                        },
                    )
                if q.get("path") == "dir/sub":
                    return httpx.Response(
                        200,
                        json={
                            "items": [
                                {
                                    "name": "b.csv",
                                    "path": "dir/sub/b.csv",
                                    "kind": "file",
                                    "size_bytes": 5,
                                    "modified_at": NOW,
                                },
                            ]
                        },
                    )
                return httpx.Response(
                    200,
                    json={
                        "items": [
                            {"name": "a.csv", "path": "a.csv", "kind": "file", "size_bytes": 4, "modified_at": NOW},
                        ]
                    },
                )
            case ("PUT", "/workspaces/sales/catalogs/sales/schemas/raw/volumes/landing/files"):
                return httpx.Response(
                    201,
                    json={
                        "name": q["path"].split("/")[-1],
                        "path": q["path"],
                        "kind": "file",
                        "size_bytes": len(body),
                        "modified_at": NOW,
                    },
                )
            case ("GET", "/workspaces/sales/catalogs/sales/schemas/raw/volumes/landing/files/content"):
                return httpx.Response(200, content=b"k,v\n1,2\n", headers={"content-type": "application/octet-stream"})
            case ("DELETE", "/workspaces/sales/catalogs/sales/schemas/raw/volumes/landing/files"):
                return httpx.Response(204)
            case ("GET", "/workspaces/sales/catalogs/sales/schemas/raw/volumes/landing/permissions/explain"):
                return httpx.Response(
                    200,
                    json={
                        "allowed": self.allow_write_volume,
                        "need": q.get("need", "WRITE VOLUME"),
                        "via": "owner" if self.allow_write_volume else None,
                        "group": "engineers" if self.allow_write_volume else None,
                        "privilege": "WRITE VOLUME" if self.allow_write_volume else None,
                        "missing": None if self.allow_write_volume else "WRITE VOLUME",
                        "summary": "allowed" if self.allow_write_volume else "missing WRITE VOLUME",
                    },
                )
            # Bundle / jobs / projects / workspace
            case ("GET", "/workspaces/sales/projects/etl"):
                return httpx.Response(200, json=PROJECT)
            case ("GET", "/workspaces/sales/projects/etl/deployment"):
                return httpx.Response(200, json={"target": self.deployed_target, "commit": "abc", "jobs": ["nightly"]})
            case ("POST", "/workspaces/sales/projects/etl/jobs/nightly/run-now"):
                return httpx.Response(200, json=JOB_RUN)
            case ("GET", "/workspaces/sales/projects/etl/jobs/nightly"):
                return httpx.Response(200, json=JOB)
            case ("PATCH", "/workspaces/sales/projects/etl/jobs/nightly"):
                enabled = json.loads(body)["enabled"]
                return httpx.Response(200, json={**JOB, "enabled": enabled})
            case ("GET", "/workspaces/sales/projects/etl/files"):
                return httpx.Response(
                    200,
                    json={
                        "items": [
                            {
                                "path": "notebooks/demo.py",
                                "sha": "sha1",
                                "state": "clean",
                                "binary": False,
                                "large": False,
                                "size": 42,
                                "kinds": ["notebook"],
                            },
                            {
                                "path": "README.md",
                                "sha": "sha2",
                                "state": "clean",
                                "binary": False,
                                "large": False,
                                "size": 10,
                                "kinds": [],
                            },
                        ]
                    },
                )
            case ("GET", "/workspaces/sales/projects/etl/file"):
                return httpx.Response(200, json=FILE_OUT)
            case ("PUT", "/workspaces/sales/projects/etl/file"):
                sent = json.loads(body)
                return httpx.Response(200, json={**FILE_OUT, "path": sent["path"], "content": sent["content"]})
            case ("DELETE", "/workspaces/sales/projects/etl/file"):
                return httpx.Response(204)
            case ("POST", "/workspaces/sales/projects/etl/commit"):
                return httpx.Response(200, json={"sha": "c123", "pushed": True, "jobs": None})
            # Secrets
            case ("GET", "/workspaces/sales/secret-scopes"):
                return httpx.Response(200, json={"items": [SCOPE]})
            case ("POST", "/workspaces/sales/secret-scopes"):
                return httpx.Response(201, json=SCOPE)
            case ("DELETE", "/workspaces/sales/secret-scopes/app"):
                return httpx.Response(204)
            case ("GET", "/workspaces/sales/secret-scopes/app/secrets"):
                return httpx.Response(200, json={"items": [SECRET_META]})
            case ("PUT", "/workspaces/sales/secret-scopes/app/secrets/API_KEY"):
                return httpx.Response(200, json=SECRET_META)
            case ("DELETE", "/workspaces/sales/secret-scopes/app/secrets/API_KEY"):
                return httpx.Response(204)
            case ("GET", "/me/secrets"):
                return httpx.Response(200, json={"items": [{**SECRET_META, "kind": "personal"}]})
            case ("PUT", "/me/secrets/MY_KEY"):
                return httpx.Response(200, json={**SECRET_META, "key": "MY_KEY", "kind": "personal"})
            case ("DELETE", "/me/secrets/MY_KEY"):
                return httpx.Response(204)
            # Warehouses / compute
            case ("GET", "/workspaces/sales/compute-profiles"):
                return httpx.Response(200, json={"workspace": "sales", "profiles": [PROFILE_INFO]})
            case ("PUT", "/workspaces/sales/compute-profiles"):
                return httpx.Response(200, json={"workspace": "sales", "profiles": [PROFILE_INFO]})
            case ("GET", "/compute-profiles"):
                return httpx.Response(200, json={"profiles": [PROFILE_ADMIN]})
            case ("POST", "/compute-profiles/small/start"):
                return httpx.Response(200, json={**PROFILE_ADMIN, "state": "starting"})
            case ("POST", "/compute-profiles/small/stop"):
                return httpx.Response(200, json={**PROFILE_ADMIN, "state": "stopping"})
            case ("GET", "/query-engines"):
                return httpx.Response(
                    200,
                    json={
                        "items": [{"id": "sqe", "available": True, "state": "ready"}],
                        "default": "sqe",
                        "row_cap": 10000,
                        "row_limits": [100, 1000, 10000],
                    },
                )
        return httpx.Response(404, json={"code": "not_found", "message": f"{request.method} {path}", "details": {}})


@pytest.fixture
def deployment(monkeypatch) -> Deployment:
    d = Deployment()
    transport = httpx.MockTransport(d)
    env = {"CIDP_TOKEN": TOKEN, "CIDP_WORKSPACE": "sales", "CIDP_CONFIG_FILE": "/nonexistent"}

    def make_client(state: cli.State) -> CIDPClient:
        return CIDPClient(state.profile, host=state.host or HOST, workspace=state.workspace, env=env,
                            transport=transport)  # fmt: skip

    monkeypatch.setattr(cli, "make_client", make_client)
    monkeypatch.setattr(cli, "_interactive", lambda: False)
    return d


def cidp(*args: str, input: str | None = None):  # noqa: A002
    return CliRunner().invoke(cli.app, list(args), input=input)


def test_fs_ls_cp_rm_mkdir(deployment, tmp_path):
    # Hierarchy listing: /Volumes -> catalogs, /Volumes/sales -> schemas, /Volumes/sales/raw -> volumes, file listing
    assert json.loads(cidp("-o", "json", "fs", "ls", "dbfs:/Volumes").stdout)[0]["name"] == "sales"
    assert json.loads(cidp("-o", "json", "fs", "ls", "/Volumes/sales").stdout)[0]["full_name"] == "sales.raw"
    r = cidp("-o", "json", "fs", "ls", "dbfs:/Volumes/sales/raw")
    assert json.loads(r.stdout)[0]["full_name"] == "sales.raw.landing"
    assert json.loads(cidp("-o", "json", "fs", "ls", "dbfs:/Volumes/sales/raw/landing").stdout)[0]["path"] == "a.csv"

    # Legacy DBFS root and traversal paths refused with exit 3
    r = cidp("fs", "ls", "dbfs:/mnt/legacy")
    assert r.exit_code == 3 and "unsupported_fs_path" in r.stderr
    assert cidp("fs", "ls", "/Volumes/sales/raw/landing/../other").exit_code == 3

    # cp local -> volume, volume -> local, volume -> volume
    src = tmp_path / "data.csv"
    src.write_bytes(b"a,b\n1,2\n")
    r = cidp("-o", "json", "fs", "cp", str(src), "dbfs:/Volumes/sales/raw/landing/in/", "--overwrite")
    assert r.exit_code == 0, r.output
    assert deployment.calls[-1][2] == {"path": "in/data.csv", "overwrite": "true"}
    assert deployment.bodies[-1] == b"a,b\n1,2\n"

    dst = tmp_path / "downloaded.csv"
    r = cidp("-o", "json", "fs", "cp", "dbfs:/Volumes/sales/raw/landing/in/data.csv", str(dst))
    assert r.exit_code == 0, r.output
    assert dst.read_bytes() == b"k,v\n1,2\n"
    assert cidp("fs", "cp", "dbfs:/Volumes/sales/raw/landing/in/data.csv", str(dst)).exit_code == 3

    r = cidp("-o", "json", "fs", "cp", "/Volumes/sales/raw/landing/in/data.csv", "/Volumes/sales/raw/landing/copy.csv")
    assert r.exit_code == 0, r.output
    assert deployment.calls[-1][2] == {"path": "copy.csv", "overwrite": "false"}
    assert deployment.bodies[-1] == b"k,v\n1,2\n"

    # rm requires confirmation without terminal; --recursive deletes nested files
    assert cidp("fs", "rm", "dbfs:/Volumes/sales/raw/landing/a.csv").exit_code == 2
    r = cidp("-o", "json", "fs", "rm", "dbfs:/Volumes/sales/raw/landing/a.csv", "--yes")
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["deleted"] == 1
    r = cidp("-o", "json", "fs", "rm", "dbfs:/Volumes/sales/raw/landing/dir", "-r", "--yes")
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["deleted"] == 2
    deleted_paths = [c[2]["path"] for c in deployment.calls[-2:] if c[0] == "DELETE"]
    assert set(deleted_paths) == {"dir/a.csv", "dir/sub/b.csv"}

    # mkdir checks WRITE VOLUME (virtual folder)
    r = cidp("-o", "json", "fs", "mkdir", "dbfs:/Volumes/sales/raw/landing/archive")
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["status"] == "virtual"
    deployment.allow_write_volume = False
    assert cidp("fs", "mkdir", "dbfs:/Volumes/sales/raw/landing/archive").exit_code == 5


def test_bundle_run(deployment):
    r = cidp("-o", "json", "bundle", "run", "etl", "nightly", "--target", "dev", "-P", "day=mon", "--wait")
    assert r.exit_code == 0, r.output
    assert json.loads(r.stdout)[0]["status"] == "succeeded"
    assert json.loads(deployment.bodies[-1]) == {"job_parameters": {"day": "mon"}}

    r = cidp("bundle", "run", "etl", "nightly", "--target", "prod")
    assert r.exit_code == 3 and "target_mismatch" in r.stderr


def test_secrets_scopes_list_put_delete_never_prints_values(deployment, tmp_path):
    assert json.loads(cidp("-o", "json", "secrets", "scopes", "list").stdout)[0]["name"] == "app"
    r = cidp("-o", "json", "secrets", "scopes", "create", "app", "--owner-group", "engineers")
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["name"] == "app"
    assert cidp("secrets", "scopes", "delete", "app").exit_code == 2
    assert cidp("secrets", "scopes", "delete", "app", "--yes").exit_code == 0

    assert json.loads(cidp("-o", "json", "secrets", "list", "app").stdout)[0]["key"] == "API_KEY"
    assert json.loads(cidp("-o", "json", "secrets", "list").stdout)[0]["kind"] == "personal"

    # put from stdin (with --debug enabled!) must never leak the secret value to stdout or stderr
    r = cidp("--debug", "-o", "json", "secrets", "put", "API_KEY", "--scope", "app", input=f"{SECRET_VALUE}\n")
    assert r.exit_code == 0, r.output
    assert json.loads(r.stdout)[0]["version"] == 2
    assert json.loads(deployment.bodies[-1]) == {"value": SECRET_VALUE}
    assert SECRET_VALUE not in r.stdout and SECRET_VALUE not in r.stderr
    assert TOKEN not in r.stdout and TOKEN not in r.stderr

    # put personal secret from file
    secret_file = tmp_path / "sec.txt"
    secret_file.write_text(f"{SECRET_VALUE}\n")
    r = cidp("-o", "json", "secrets", "put", "MY_KEY", "--from-file", str(secret_file))
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["key"] == "MY_KEY"
    assert SECRET_VALUE not in r.output

    assert cidp("secrets", "delete", "API_KEY", "--scope", "app").exit_code == 2
    assert cidp("secrets", "delete", "API_KEY", "--scope", "app", "--yes").exit_code == 0
    assert cidp("secrets", "delete", "MY_KEY", "--yes").exit_code == 0


def test_warehouses_and_compute_alias(deployment):
    for group in ("warehouses", "compute"):
        r = cidp("-o", "json", group, "list")
        assert r.exit_code == 0 and json.loads(r.stdout)[0]["name"] == "small"
        r = cidp("-o", "json", group, "list", "--all")
        assert r.exit_code == 0 and json.loads(r.stdout)[0]["controlled"] is True
        r = cidp("-o", "json", group, "get", "small")
        assert r.exit_code == 0 and json.loads(r.stdout)[0]["size"] == "small"
        assert cidp(group, "get", "missing").exit_code == 6
        r = cidp("-o", "json", group, "start", "small")
        assert r.exit_code == 0 and json.loads(r.stdout)[0]["state"] == "starting"
        r = cidp("-o", "json", group, "stop", "small")
        assert r.exit_code == 0 and json.loads(r.stdout)[0]["state"] == "stopping"
        r = cidp("-o", "json", group, "bind", "small", "--default", "small")
        assert r.exit_code == 0 and json.loads(deployment.bodies[-1]) == {"profiles": ["small"], "default": "small"}
        r = cidp("-o", "text", group, "engines")
        assert r.exit_code == 0 and "sqe" in r.stdout


def test_auth_profiles_env_describe_and_token_refusal(deployment, monkeypatch, tmp_path):
    cfg = tmp_path / "connections.toml"
    cfg.write_text(
        'default_connection_name = "dev"\n\n'
        '[dev]\nhost = "https://portal.example.org"\nworkspace = "sales"\nauth = "browser"\n\n'
        '[etl]\nhost = "https://portal.example.org"\nauth = "client_credentials"\nclient_id = "svc-etl"\n'
    )
    cfg.chmod(0o600)
    monkeypatch.setenv("CIDP_CONFIG_FILE", str(cfg))
    for k in ("CIDP_HOST", "CIDP_TOKEN", "CIDP_PROFILE", "CIDP_WORKSPACE", "CIDP_CLIENT_ID", "CIDP_CLIENT_SECRET"):
        monkeypatch.delenv(k, raising=False)

    r = cidp("-o", "json", "auth", "profiles")
    assert r.exit_code == 0, r.output
    profiles = json.loads(r.stdout)
    assert [(p["name"], p["default"]) for p in profiles] == [("dev", True), ("etl", False)]

    r = cidp("-p", "dev", "-o", "text", "auth", "env")
    assert r.exit_code == 0, r.output
    assert "export CIDP_HOST=https://portal.example.org" in r.stdout
    assert "export CIDP_WORKSPACE=sales" in r.stdout
    assert "SECRET" not in r.stdout and "TOKEN" not in r.stdout

    r = cidp("-p", "dev", "-o", "json", "auth", "env")
    assert json.loads(r.stdout) == {
        "env": {"CIDP_HOST": "https://portal.example.org", "CIDP_PROFILE": "dev", "CIDP_WORKSPACE": "sales"}
    }

    r = cidp("-o", "json", "auth", "describe")
    assert r.exit_code == 0, r.output
    desc = json.loads(r.stdout)[0]
    assert desc["username"] == "robin" and desc["host"] == HOST and TOKEN not in r.output

    r = cidp("auth", "token")
    assert r.exit_code == 3 and "token_not_printed" in r.stderr and TOKEN not in r.output


def test_workspace_ls_import_export_delete_mkdirs(deployment, tmp_path):
    r = cidp("-o", "json", "workspace", "ls", "etl", "notebooks")
    assert r.exit_code == 0, r.output
    assert [e["path"] for e in json.loads(r.stdout)] == ["notebooks/demo.py"]

    out_file = tmp_path / "exported.py"
    r = cidp("workspace", "export", "etl", "notebooks/demo.py", str(out_file))
    assert r.exit_code == 0, r.output
    assert "print('hi')" in out_file.read_text()
    assert cidp("workspace", "export", "etl", "notebooks/demo.py", str(out_file)).exit_code == 3
    assert "print('hi')" in cidp("workspace", "export", "etl", "notebooks/demo.py").stdout

    r = cidp("-o", "json", "workspace", "import", "etl", str(out_file), "notebooks/new.py", "--commit", "Add notebook")
    assert r.exit_code == 0, r.output
    out = json.loads(r.stdout)[0]
    assert out["path"] == "notebooks/new.py" and out["commit"]["sha"] == "c123"

    r = cidp("-o", "json", "workspace", "mkdirs", "etl", "notebooks/sub")
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["path"] == "notebooks/sub/.gitkeep"

    assert cidp("workspace", "delete", "etl", "notebooks/new.py").exit_code == 2
    assert cidp("workspace", "delete", "etl", "notebooks/new.py", "--yes").exit_code == 0


def test_catalogs_schemas_tables_jobs_crud_and_debug_flag(deployment):
    # Catalogs CRUD
    assert json.loads(cidp("-o", "json", "catalogs", "get", "finance").stdout)[0]["name"] == "finance"
    assert cidp("catalogs", "create", "finance").exit_code == 2
    r = cidp("-o", "json", "catalogs", "create", "finance", "--owner-group", "fin-admins", "--isolation", "isolated")
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["name"] == "finance"
    r = cidp("-o", "json", "catalogs", "create", "sales", "--in-workspace")
    assert r.exit_code == 0 and deployment.calls[-1][:2] == ("POST", "/workspaces/sales/catalogs")
    r = cidp("-o", "json", "catalogs", "update", "finance", "--comment", "Updated")
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["comment"] == "Updated"
    assert cidp("catalogs", "delete", "finance").exit_code == 2
    assert cidp("catalogs", "delete", "finance", "--yes").exit_code == 0

    # Schemas CRUD
    assert json.loads(cidp("-o", "json", "schemas", "get", "raw").stdout)[0]["full_name"] == "sales.raw"
    assert json.loads(cidp("-o", "json", "schemas", "create", "raw").stdout)[0]["name"] == "raw"
    assert cidp("schemas", "delete", "raw").exit_code == 2
    assert cidp("schemas", "delete", "raw", "--force", "--yes").exit_code == 0
    assert deployment.calls[-1][2] == {"confirm": "raw"}

    # Tables CRUD
    r = cidp("-o", "json", "tables", "create", "raw.orders", "--column", "id:bigint", "--column", "name:varchar")
    assert r.exit_code == 0, r.output
    assert json.loads(deployment.bodies[-1])["sql"] == 'CREATE TABLE "sales"."raw"."orders" ("id" bigint, "name" varchar)'
    r = cidp("-o", "json", "tables", "create", "raw.orders", "--as-select", "SELECT 1 AS id")
    assert r.exit_code == 0
    assert json.loads(deployment.bodies[-1])["sql"] == 'CREATE TABLE "sales"."raw"."orders" AS SELECT 1 AS id'
    r = cidp("-o", "json", "tables", "update", "raw.orders", "--classification", "confidential",
             "--column-classification", "id=pii")  # fmt: skip
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["classification"] == "confidential"
    assert cidp("tables", "delete", "raw.orders").exit_code == 2
    assert cidp("tables", "delete", "raw.orders", "--if-exists", "--yes").exit_code == 0
    assert json.loads(deployment.bodies[-1])["sql"] == 'DROP TABLE IF EXISTS "sales"."raw"."orders"'

    # Jobs get + update
    assert json.loads(cidp("-o", "json", "jobs", "get", "etl", "nightly").stdout)[0]["name"] == "nightly"
    r = cidp("-o", "json", "jobs", "update", "etl", "nightly", "--disabled")
    assert r.exit_code == 0 and json.loads(r.stdout)[0]["enabled"] is False

    # --debug logs HTTP requests/responses to stderr and redacts token; -o text works cleanly
    r = cidp("--debug", "-o", "text", "catalogs", "get", "finance")
    assert r.exit_code == 0, r.output
    assert "debug: GET /api/data/v1/catalogs/finance" in r.stderr
    assert "<- GET /api/data/v1/catalogs/finance 200" in r.stderr
    assert TOKEN not in r.stderr and TOKEN not in r.stdout
