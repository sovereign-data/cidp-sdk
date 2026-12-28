"""Optional integration checks against ai-portal-data's v1 application. Run with make service-workflows."""

import asyncio

import pytest
from dulwich.repo import Repo
from tests.test_data_dashboards import ANALYST, BAR, ENGINEER, SQL, data_db, events, explore_app, explore_svc  # noqa: F401
from tests.test_data_project_settings import (  # noqa: F401
    ENG,
    OPERATE,
    app_for,
    heads,
    keep_git_settings,
    owners,
    remote,
    second,
    with_token,
)
from tests.test_sdk_dbx_migrator_contract import HOST, TOKEN, Bridge, memory_keyring  # noqa: F401

from cidp_sdk import CIDPClient, Conflict, NotFound, PreconditionFailed


@pytest.mark.asyncio
async def test_shared_dashboard_and_trusted_query(data_db, events):  # noqa: F811
    svc = explore_svc([])
    loop = asyncio.get_running_loop()

    def sdk(who, actions):
        return CIDPClient(host=HOST, token=TOKEN, env={}, transport=Bridge(explore_app(data_db, who, svc, actions), loop))

    def run():
        with sdk(ENGINEER, ("view", "operate")) as c:
            q = c.saved_queries.create("ws1", "Sales", SQL, shared=True)
            private = c.saved_queries.create("ws1", "Private", SQL)
            ch = c.charts.create("ws1", q.id, "Orders", BAR, version=q.version)
            assert list(c.charts.list("ws1", q.id))[0].id == ch.id
            d = c.dashboards.create("ws1", "Sales", shared=True)
            w = c.dashboards.create_widget(
                "ws1",
                d.id,
                dict(page_id=d.pages[0].id, kind="chart", saved_query_id=q.id, chart_id=ch.id),
                version=d.version,
            )
            with pytest.raises(PreconditionFailed):
                c.dashboards.update("ws1", d.id, {"name": "Stale"}, version=d.version)
            d = c.dashboards.get("ws1", d.id)
            hidden = c.dashboards.create_widget(
                "ws1", d.id, dict(page_id=d.pages[0].id, kind="table", saved_query_id=private.id), version=d.version
            )
            s = c.spaces.create("ws1", dict(name="Sales", shared=True, trusted_queries=[q.id]))
        with sdk(ANALYST, ("view",)) as c:
            assert len(list(c.dashboards.list_widgets("ws1", d.id, limit=1))) == 2
            with pytest.raises(NotFound) as err:
                c.dashboards.run_widget("ws1", d.id, hidden.id)
            assert err.value.details["reason"] == "no_access"
            result = c.dashboards.run_widget("ws1", d.id, w.id)
            assert result.chart.kind == "bar" and result.ran_as == ANALYST.username
            assert c.spaces.run_trusted("ws1", s.id, q.id).ran_as == ANALYST.username
            assert svc.engine.run.await_args.kwargs["token"] == ANALYST.token

    await asyncio.to_thread(run)


@pytest.mark.asyncio
async def test_project_remote_lifecycle(data_db, events, remote, second, tmp_path):  # noqa: F811
    """Only temporary Git repositories are served by the data service's remote fixture."""
    await owners(data_db)
    await with_token(data_db, ENG, remote)
    third = Repo.init_bare(str(tmp_path / "third.git"), mkdir=True)
    remote.backend["/third.git"] = third
    third_url = remote.url.replace("etl.git", "third.git")
    loop = asyncio.get_running_loop()

    def run():
        bridge = Bridge(app_for(data_db, ENG, OPERATE), loop)
        with CIDPClient(host=HOST, token=TOKEN, env={}, transport=bridge) as c:
            projects = c.projects
            projects.create("ws1", "local", name="Local")
            projects.save_file("ws1", "local", "main", "daily.sql", "select 1\n")
            first = projects.commit("ws1", "local", "main", "First")
            with pytest.raises(Conflict):
                projects.update("ws1", "local", git_url=remote.url)
            assert projects.get("ws1", "local").git_url is None
            linked = projects.update("ws1", "local", git_url=second.url)
            assert linked.git[0].state == "pushed" and heads(second)["main"] == first.sha
            moved = projects.update("ws1", "local", git_url=third_url)
            assert moved.git_url == third_url and third.refs[b"refs/heads/main"].decode() == first.sha
            detached = projects.update("ws1", "local", git_url="")
            assert detached.git_url is None and detached.branches[0].head_sha == first.sha
            projects.save_file("ws1", "local", "main", "later.sql", "select 2\n")
            assert projects.commit("ws1", "local", "main", "Next").sha != first.sha
            assert third.refs[b"refs/heads/main"].decode() == first.sha

    try:
        await asyncio.to_thread(run)
    finally:
        third.close()
