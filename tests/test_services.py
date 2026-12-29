"""The SDK's services against the contract (OpenSpec change data-api-consistency, task 4.1, AC-9).

Every ``stable`` and ``preview`` operation of ``openapi-v1.json`` is a method of a service or named in
``NOT_IN_SDK`` with a reason, and the ``internal`` operations the SDK calls all the same (``INTERNAL_OPERATIONS``) have
a method each; every method, called with stand-in arguments, sends its operation's method and path;
``_operations.py`` is the one the generator writes from the committed contract.
"""

from __future__ import annotations

import importlib.util
import inspect
import io
import json
import re
import warnings
from collections.abc import Callable, Iterator
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

import httpx
import pydantic
import pytest

from cidp_sdk import PreviewWarning, services
from cidp_sdk import _models as m
from cidp_sdk._http import Http
from cidp_sdk._operations import INTERNAL_OPERATIONS, OPERATIONS
from cidp_sdk.errors import InvalidParameter, NotFound, TransportError

ROOT = Path(__file__).resolve().parents[1]
API = "/api/data/v1"
ALL = {**OPERATIONS, **INTERNAL_OPERATIONS}

# Arguments a stand-in string cannot fill: bodies passed whole, and lists of grants or changes.
WHOLE = {
    "alert": {
        "name": "Late orders",
        "saved_query_id": "q",
        "column": "n",
        "op": ">",
        "threshold": 10,
        "schedule": {"cron": "0 7 * * *"},
    },
    "spec": {"kind": "bar", "x": "day", "series": ["count"]},
    "space": {"name": "Daily"},
    "dashboard": {"name": "Daily", "pages": [{"name": "Overview"}]},
    "widget": {"kind": "text", "page_id": "p", "text": "Daily"},
    "term": {"name": "t", "version": 1},
    "destination": {"name": "d", "kind": "webhook", "url": "https://hooks.example.org/x"},
    "changes": [{"principal": "SG-A", "add": ["SELECT"]}],
    "grants": [],
    "ids": ["a"],
    "to": io.BytesIO(),
}


def methods() -> Iterator[tuple[str, str, Callable[..., Any]]]:
    """(class, method name, function) for every method marked with an operation."""
    for cls_name, cls in inspect.getmembers(services, inspect.isclass):
        if issubclass(cls, services._Service) and cls is not services._Service:
            for name, fn in vars(cls).items():
                if hasattr(fn, "operation"):
                    yield cls_name, name, fn


def stand_in(name: str, annotation: str) -> Any:
    if name == "changes" and "Update" in annotation:
        return {"title": "Daily"} if "WidgetUpdate" in annotation else {"name": "Daily"}
    if name == "ids" and "int" in annotation:
        return [1]
    if name == "changes" and "GovernanceChange" in annotation:
        return [{"op": "grant", "schema": "s", "group": "SG-A", "privilege": "SELECT"}]
    if name in WHOLE:
        return WHOLE[name]
    if "bytes" in annotation:
        return b"data"
    if annotation.startswith("Sequence"):
        return ["a"]
    if annotation.startswith("bool"):
        return True
    if annotation.startswith("int"):
        return 1
    return "x1"


def arguments(fn: Callable[..., Any]) -> dict[str, Any]:
    """Stand-ins for the required parameters (the optional ones keep their defaults)."""
    sig = inspect.signature(inspect.unwrap(fn))
    return {n: stand_in(n, str(p.annotation)) for n, p in list(sig.parameters.items())[1:]
            if p.default is inspect.Parameter.empty and p.kind is not p.VAR_KEYWORD}  # fmt: skip


def template(operation_id: str) -> re.Pattern[str]:
    path = ALL[operation_id][1]
    return re.compile("^" + re.escape(API) + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(path)) + "$")


def test_every_public_operation_is_in_the_sdk_or_named_as_left_out() -> None:
    covered = {fn.operation for _, _, fn in methods()} - set(INTERNAL_OPERATIONS)
    assert covered <= set(OPERATIONS), covered - set(OPERATIONS)
    left_out = set(services.NOT_IN_SDK)
    assert left_out <= set(OPERATIONS), left_out - set(OPERATIONS)
    assert not covered & left_out, covered & left_out
    assert set(OPERATIONS) == covered | left_out, sorted(set(OPERATIONS) - covered - left_out)
    assert all(reason.strip() for reason in services.NOT_IN_SDK.values())


def test_each_internal_operation_in_the_sdk_has_a_method() -> None:
    covered = {fn.operation for _, _, fn in methods()}
    assert set(INTERNAL_OPERATIONS) <= covered, set(INTERNAL_OPERATIONS) - covered
    assert not set(INTERNAL_OPERATIONS) & set(OPERATIONS)
    assert {v[2] for v in INTERNAL_OPERATIONS.values()} == {"internal"}


@pytest.mark.parametrize(("cls", "name", "fn"), list(methods()), ids=lambda v: v if isinstance(v, str) else "")
def test_each_method_sends_its_operation(cls: str, name: str, fn: Callable[..., Any]) -> None:
    sent: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json={"items": []}, headers={"etag": '"1"'})

    http = Http("https://portal.example.org", None, transport=httpx.MockTransport(answer))
    service = getattr(services, cls)(http)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", PreviewWarning)
        try:
            result = getattr(service, name)(**arguments(fn))
            if isinstance(result, Iterator):
                list(result)
        except (pydantic.ValidationError, KeyError, TypeError, ValueError, OSError):
            pass  # the stand-in answer fits no model; the request is what is checked
    assert sent, f"{cls}.{name} sent nothing"
    method, _, _, _ = ALL[fn.operation]
    last = sent[-1]
    assert last.method == method, f"{cls}.{name}: {last.method}, the contract says {method}"
    assert template(fn.operation).match(last.url.path), f"{cls}.{name}: {last.url.path} is not {fn.operation}"


def test_operations_are_current() -> None:
    spec = importlib.util.spec_from_file_location("sdk_models", ROOT / "scripts" / "sdk_models.py")
    assert spec and spec.loader
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    contract = (ROOT / "contract" / "openapi-v1.json").read_text()
    committed = (ROOT / "src" / "cidp_sdk" / "_operations.py").read_text()
    assert committed == gen.render_operations(contract), "run make sdk-models"


def test_lineage_get_sends_columns_and_indirect() -> None:
    """``columns="all"`` and ``indirect="dataset"`` reach the query (ai-portal-data data-dbt-lineage-quality DL-5)."""
    sent: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json={})

    service = services.Lineage(Http("https://portal.example.org", None, transport=httpx.MockTransport(answer)))
    with pytest.raises(pydantic.ValidationError):
        service.get("sales", "finance", "raw", "orders", columns="all", indirect="dataset")
    assert dict(sent[-1].url.params) == {"columns": "all", "indirect": "dataset"}


def _sent_through() -> tuple[list[httpx.Request], Callable[[str], Any]]:
    """A recorder of requests and a factory of services answering ``{}`` (which fits no model: the request is what
    is checked)."""
    sent: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json={}, headers={"etag": '"1"'})

    http = Http("https://portal.example.org", None, transport=httpx.MockTransport(answer))
    return sent, lambda cls: getattr(services, cls)(http)


def test_statements_execute_sends_parameters() -> None:
    """Values for ``:name`` markers reach the body typed as the server checks them (data-parameters PA-2): a mapping's
    types come from the Python values, ``Given`` rows go as they are, and no ``parameters`` means none sent."""
    sent, service = _sent_through()
    statements = service("Statements")
    with pytest.raises(pydantic.ValidationError):
        statements.execute("sales", "SELECT :r, :y, :ok, :amount, :day, :at",
                           parameters={"r": "eu", "y": 2026, "ok": True, "amount": Decimal("1.50"),
                                       "day": date(2026, 10, 15), "at": datetime(2026, 10, 15, 8, 30)})  # fmt: skip
    given = json.loads(sent[-1].content)["parameters"]
    assert [(g["name"], g["type"], g["value"]) for g in given] == [
        ("r", "string", "eu"), ("y", "integer", 2026), ("ok", "boolean", True), ("amount", "decimal", "1.50"),
        ("day", "date", "2026-10-15"), ("at", "timestamp", "2026-10-15 08:30:00")]  # fmt: skip
    with pytest.raises(pydantic.ValidationError):
        statements.explain("sales", "SELECT :x", parameters=[{"name": "x", "type": "integer", "value": 42}])
    row = json.loads(sent[-1].content)["parameters"][0]
    assert (row["name"], row["type"], row["value"]) == ("x", "integer", 42)
    with pytest.raises(pydantic.ValidationError):
        statements.execute("sales", "SELECT 1")
    assert "parameters" not in json.loads(sent[-1].content)


@pytest.mark.parametrize("value", [None, 1.5, ["eu", "us"], datetime(2026, 1, 1, tzinfo=UTC), {"a": 1}])
def test_statements_refuse_a_value_with_no_type(value: Any) -> None:
    """A mapping value the server would refuse, or whose type cannot be told, is refused before sending: ``None`` (no
    definition, so no default), a float, a list (a multiselect needs its choices), an aware timestamp."""
    sent, service = _sent_through()
    with pytest.raises(InvalidParameter, match="Parameter p"):
        service("Statements").execute("sales", "SELECT :p", parameters={"p": value})
    assert not sent


def test_statements_fill_a_saved_querys_definitions() -> None:
    """``definitions=`` (a saved query's ``parameters``) keeps their types, choices and defaults; the mapping fills
    values, one left out runs with its default, and a name with no definition is refused."""
    sent, service = _sent_through()
    statements = service("Statements")
    definitions = [m.Definition(name="region", type="dropdown", choices=["eu", "us"], default="eu"),
                   {"name": "day", "type": "date"}]  # fmt: skip
    statements.export("sales", "SELECT :region, :day", parameters={"day": date(2026, 10, 15)},
                      definitions=definitions)  # fmt: skip
    rows = {r["name"]: r for r in json.loads(sent[-1].content)["parameters"]}
    assert (rows["region"]["type"], rows["region"]["choices"], rows["region"].get("value")) == (
        "dropdown", ["eu", "us"], None)  # fmt: skip
    assert (rows["day"]["type"], rows["day"]["value"]) == ("date", "2026-10-15")
    count = len(sent)
    with pytest.raises(InvalidParameter, match="Parameter other is not defined"):
        statements.execute("sales", "SELECT :region", parameters={"other": "x"}, definitions=definitions)
    assert len(sent) == count


def test_saved_queries_keep_parameter_definitions() -> None:
    """A saved query carries a definition per marker; ``update`` changes them (data-parameters PA-2)."""
    sent, service = _sent_through()
    saved = service("SavedQueries")
    definitions = [{"name": "region", "type": "dropdown", "choices": ["eu", "us"], "default": "eu"}]
    with pytest.raises(pydantic.ValidationError):
        saved.create("sales", "orders", "SELECT * FROM o WHERE r = :region", parameters=definitions)
    kept = json.loads(sent[-1].content)["parameters"][0]
    assert (kept["name"], kept["type"], kept["choices"], kept["default"]) == ("region", "dropdown", ["eu", "us"], "eu")
    with pytest.raises(pydantic.ValidationError):
        saved.update("sales", "q1", etag='"1"', parameters=[])
    assert json.loads(sent[-1].content)["parameters"] == []
    with pytest.raises(pydantic.ValidationError):
        saved.update("sales", "q1", etag='"1"', name="orders2")
    assert "parameters" not in json.loads(sent[-1].content)


def test_jobs_get_sends_runs_and_latest_run() -> None:
    """``expand=runs`` with its ``runs`` count, and ``latest_run``, reach the query (C18.5)."""
    sent, service = _sent_through()
    jobs = service("Jobs")
    with pytest.raises(pydantic.ValidationError):
        jobs.get("sales", "fin", "nightly", expand=["runs", "latest_run"], runs=5)
    assert dict(sent[-1].url.params) == {"expand": "runs,latest_run", "runs": "5"}
    with pytest.raises(pydantic.ValidationError):
        jobs.get("sales", "fin", "nightly")
    assert dict(sent[-1].url.params) == {}


class _Body(httpx.SyncByteStream):
    """An answer body sent in pieces, which can break off after ``fail_after`` of them."""

    def __init__(self, pieces: list[bytes], fail_after: int | None = None):
        self.pieces, self.fail_after, self.sent, self.closed = pieces, fail_after, 0, False

    def __iter__(self) -> Iterator[bytes]:
        for piece in self.pieces:
            if self.fail_after is not None and self.sent >= self.fail_after:
                raise httpx.ReadError("connection reset")
            self.sent += 1
            yield piece

    def close(self) -> None:
        self.closed = True


def _volumes(answer: Callable[[httpx.Request], httpx.Response]) -> services.Volumes:
    return services.Volumes(Http("https://portal.example.org", None, transport=httpx.MockTransport(answer)))


VOL = ("sales", "sales", "landing", "raw")


def test_volumes_stream_answers_chunks_and_closes_the_connection() -> None:
    """data-cli-coverage 5.2: a download is streamed in chunks, never whole in memory, and the connection closes."""
    body = _Body([b"a" * 700, b"b" * 700, b"c" * 100])
    sent: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, stream=body, headers={"content-type": "application/octet-stream"})

    volumes = _volumes(answer)
    chunks = volumes.stream(*VOL, "in/a.bin", chunk_size=512)
    assert sent and sent[0].url.params["path"] == "in/a.bin"
    assert body.sent == 0  # nothing read before the caller asks
    got = list(chunks)
    assert all(len(c) <= 512 for c in got) and len(got) >= 3
    assert b"".join(got) == b"a" * 700 + b"b" * 700 + b"c" * 100
    assert body.closed

    stopped = _Body([b"x" * 10] * 5)
    early = _volumes(lambda r: httpx.Response(200, stream=stopped)).stream(*VOL, "in/a.bin", chunk_size=10)
    next(early)
    early.close()
    assert stopped.closed and stopped.sent < 5
    assert volumes.download(*VOL, "in/a.bin") == b"a" * 700 + b"b" * 700 + b"c" * 100  # whole, as before


def test_volumes_stream_raises_a_refusal_before_the_first_chunk() -> None:
    volumes = _volumes(lambda r: httpx.Response(404, json={"error_code": "not_found", "message": "no such file"}))
    with pytest.raises(NotFound):
        volumes.stream(*VOL, "in/missing.bin")
    with pytest.raises(NotFound):
        volumes.download_to(*VOL, "in/missing.bin", io.BytesIO())


def test_volumes_download_to_writes_whole_files_only(tmp_path: Path) -> None:
    """A complete download is renamed into place; a broken one leaves the old file and no part file."""
    target = tmp_path / "a.bin"
    good = _volumes(lambda r: httpx.Response(200, stream=_Body([b"12345", b"67890"])))
    assert good.download_to(*VOL, "in/a.bin", target, chunk_size=4) == 10
    assert target.read_bytes() == b"1234567890"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.bin"]

    broken = _volumes(lambda r: httpx.Response(200, stream=_Body([b"new", b"data", b"lost"], fail_after=2)))
    with pytest.raises(TransportError, match="broke off"):
        broken.download_to(*VOL, "in/a.bin", str(target))
    assert target.read_bytes() == b"1234567890"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.bin"]

    out = io.BytesIO()
    assert good.download_to(*VOL, "in/a.bin", out) == 10 and out.getvalue() == b"1234567890"


def test_volumes_create_an_external_volume() -> None:
    """ai-portal-data data-file-arrival FA5 (catalog 1.13): an external volume over a storage location's prefix."""
    sent: list[httpx.Request] = []
    info = {"volume_id": "v1", "name": "orders", "catalog_name": "sales", "schema_name": "landing",
            "full_name": "sales.landing.orders", "volume_type": "EXTERNAL", "storage_location": "landing",
            "storage_path": "orders", "comment": None, "owner_group": None, "privileges": ["READ VOLUME"],
            "read_only": False, "created_at": "2026-11-28T12:00:00Z", "created_by": "admin"}  # fmt: skip

    def answer(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(201, json=info)

    volumes = _volumes(answer)
    v = volumes.create("sales", "sales", "landing", "orders", storage_location="landing", storage_path="orders")
    assert json.loads(sent[-1].content) == {"name": "orders", "volume_type": "EXTERNAL",
                                            "storage_location": "landing", "storage_path": "orders"}  # fmt: skip
    assert (v.volume_type, v.storage_location, v.storage_path) == ("EXTERNAL", "landing", "orders")
    volumes.create("sales", "sales", "landing", "raw")
    assert json.loads(sent[-1].content) == {"name": "raw", "volume_type": "MANAGED"}


def test_storage_location_grants() -> None:
    """ai-portal-data data-file-arrival FA8 (catalog 1.14): CREATE EXTERNAL VOLUME granted on a storage location."""
    sent: list[httpx.Request] = []
    grants = {"grants": [{"group": "CUST_data", "privilege": "CREATE EXTERNAL VOLUME", "granted_by": "admin",
                          "granted_at": "2026-11-28T12:00:00Z"}]}  # fmt: skip

    def answer(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json=grants)

    locations = services.StorageLocations(Http("https://portal.example.org", None, transport=httpx.MockTransport(answer)))
    got = locations.permissions("landing")
    assert (sent[-1].method, sent[-1].url.path) == ("GET", "/api/data/v1/storage-locations/landing/permissions")
    assert [(g.group, g.privilege) for g in got.grants] == [("CUST_data", "CREATE EXTERNAL VOLUME")]
    locations.update_permissions("landing", grants=[{"group": "CUST_data", "privilege": "CREATE EXTERNAL VOLUME"}])
    assert sent[-1].method == "PUT"
    assert json.loads(sent[-1].content) == {"grants": [{"group": "CUST_data", "privilege": "CREATE EXTERNAL VOLUME"}]}


def _recording(service: type[services._Service], answers: list[dict[str, Any]]) -> tuple[Any, list[httpx.Request]]:
    """A service whose requests are kept, answered in turn from ``answers``."""
    sent: list[httpx.Request] = []

    def answer(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(200, json=answers[min(len(sent), len(answers)) - 1])

    return service(Http("https://portal.example.org", None, transport=httpx.MockTransport(answer))), sent


UPLOAD = {"upload_id": "u1", "scope": "personal", "mine": True, "format": "csv", "options": {"delimiter": ";"},
          "size_bytes": 3, "state": "STAGED", "scanner": "clamd", "catalog": "sales",
          "created_at": "2026-11-29T00:00:00Z"}  # fmt: skip


def test_ac6_uploads_from_volume_sends_the_volume_file() -> None:
    """ai-portal-data data-volumes V6: a volume's file is staged as an upload; the body names it by catalog, schema
    (sent as ``schema``), volume and path."""
    uploads, sent = _recording(services.Uploads, [UPLOAD])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", PreviewWarning)
        staged = uploads.from_volume("sales", "sales", "landing", "raw", "in/a.csv", "csv", delimiter=";")
    assert sent[-1].method == "POST" and sent[-1].url.path == f"{API}/workspaces/sales/uploads/from-volume"
    want = {"catalog": "sales", "schema": "landing", "volume": "raw", "path": "in/a.csv", "format": "csv",
            "delimiter": ";", "header": True}  # fmt: skip
    assert json.loads(sent[-1].content) == want
    assert staged.state == "STAGED" and staged.mine


def test_ac8_volumes_import_bundle_sends_the_bundle_and_reads_the_report() -> None:
    """ai-portal-data data-volumes V8: a dbx-migrator bundle's volumes, grants and principal map; the answer counts
    what was not imported by reason."""
    out = {"created": ["sales.landing.raw"], "existing": [], "grants_added": 1, "grants_unchanged": 0,
           "reported": [{"reason": "unmapped_group", "kind": "grant", "count": 2}]}  # fmt: skip
    volumes, sent = _recording(services.Volumes, [out])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", PreviewWarning)
        got = volumes.import_bundle("sales", "sales", "prod/sales",
                                    volumes=[{"ref": "sales.landing.raw", "volume_type": "MANAGED"}],
                                    grants=[{"principal": "group:account/analysts", "securable": "sales.landing.raw",
                                             "privilege": "read"}],
                                    principals={"group:account/analysts": "SG-DataAnalysts"})  # fmt: skip
    assert sent[-1].url.path == f"{API}/workspaces/sales/catalogs/sales/volumes/import"
    body = json.loads(sent[-1].content)
    assert body["source"] == "prod/sales" and body["principals"] == {"group:account/analysts": "SG-DataAnalysts"}
    assert body["grants"][0] == {"principal": "group:account/analysts", "securable": "sales.landing.raw",
                                 "privilege": "read", "inherited": False}  # fmt: skip
    assert got.created == ["sales.landing.raw"] and got.reported[0].reason == "unmapped_group"


LEDGER_ITEM = {"id": "00000000-0000-0000-0000-000000000001", "state": "failed", "reason": "scan_refused",
               "attempts": 3, "rows": None, "snapshot_id": None, "size_bytes": 10, "modified_at": None,
               "created_at": "2026-11-29T00:00:00Z", "updated_at": "2026-11-29T00:00:00Z"}  # fmt: skip


def test_ai6_jobs_ledger_follows_the_cursor_and_filters_by_state() -> None:
    """ai-portal-data data-auto-ingest: an ``auto_ingest`` task's ledger is a listing that follows ``next_cursor``."""
    second = {**LEDGER_ITEM, "id": "00000000-0000-0000-0000-000000000002"}
    jobs, sent = _recording(services.Jobs, [{"items": [LEDGER_ITEM], "next_cursor": "c2"},
                                            {"items": [second], "next_cursor": None}])  # fmt: skip
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", PreviewWarning)
        got = list(jobs.ledger("sales", "etl", "nightly", "load", state="failed", limit=1))
    assert [i.id for i in got] == [LEDGER_ITEM["id"], second["id"]]
    assert sent[0].url.path == f"{API}/workspaces/sales/projects/etl/jobs/nightly/tasks/load/ledger"
    assert dict(sent[0].url.params) == {"state": "failed", "limit": "1"}
    assert dict(sent[1].url.params) == {"state": "failed", "limit": "1", "cursor": "c2"}


def test_ai6_jobs_ledger_summary_and_retry() -> None:
    summary = {"counts": {"failed": 1}, "volume": "sales.landing.raw", "table": "sales.raw.orders",
               "paths_visible": False, "max_attempts": 3}  # fmt: skip
    jobs, sent = _recording(services.Jobs, [summary, {**LEDGER_ITEM, "state": "pending", "attempts": 0}])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", PreviewWarning)
        got = jobs.ledger_summary("sales", "etl", "nightly", "load")
        retried = jobs.retry_ledger_item("sales", "etl", "nightly", "load", LEDGER_ITEM["id"])
    assert got.counts == {"failed": 1} and got.max_attempts == 3 and not got.paths_visible
    assert sent[1].method == "POST"
    assert sent[1].url.path.endswith(f"/jobs/nightly/tasks/load/ledger/{LEDGER_ITEM['id']}/retry")
    assert retried.state == "pending" and retried.attempts == 0


@pytest.mark.parametrize("url", ["   ", "https://[", "https://user:example@git.example.org/team/project.git"])
def test_project_update_rejects_bad_remotes_before_sending(url):
    sent, service = _sent_through()
    with pytest.raises(InvalidParameter) as err:
        service("Projects").update("sales", "etl", git_url=url)
    assert url not in str(err.value)
    assert not sent
