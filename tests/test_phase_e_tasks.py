"""Clean bundled-task acceptance through the generic runner and a disposable database schema."""
import os
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from qa_poc.builds import build
from qa_poc.config import Settings
from qa_poc.experiments import PublicJob, backed_reload, backed_removal, load, run_public_job
from scripts.phase_e_public_drafts import drafts
from test_integration import free_app_url
from test_phase_c import plan, step


@pytest.mark.skipif(os.getenv("QA_INTEGRATION") != "1", reason="Requires local Chromium and PostgreSQL")
def test_bundled_task_candidates_run_through_generic_browser(tmp_path, monkeypatch):
    cfg = Settings(runs_dir=tmp_path / "runs")
    schema = "phase_e_tasks_" + uuid4().hex[:12]
    app_url = free_app_url()
    app_database = make_url(cfg.test_database_url.get_secret_value()).update_query_dict(
        {"options": f"-csearch_path={schema}"})
    verifier_url = make_url(cfg.verifier_database_url.get_secret_value())
    engine = create_engine(app_database, connect_args={"connect_timeout": 5})
    verifier = engine.dialect.identifier_preparer.quote(verifier_url.username)
    source = build("clean", tmp_path / "source")
    with engine.begin() as db:
        db.execute(text(f"CREATE SCHEMA {schema}"))
    for suffix, user in (("A", "user_a"), ("B", "user_b")):
        monkeypatch.setenv(f"QA_BROWSER_TASK_{suffix}_USER", user)
        monkeypatch.setenv(f"QA_BROWSER_TASK_{suffix}_PASSWORD", cfg.password(user))
    monkeypatch.setenv("QA_VERIFIER_TASK_DB_URL", cfg.verifier_database_url.get_secret_value())
    matrix = load(Path("docs/phase-e-matrix.json"))
    jobs = list(drafts(matrix, {"tasks": app_url}, None, schema))
    assert len(jobs) == 5
    try:
        with (tmp_path / "server.log").open("w", encoding="utf-8") as server_log:
            env = {**os.environ, "APP_SOURCE": str(source), "APP_URL": app_url,
                   "TEST_DATABASE_URL": app_database.render_as_string(hide_password=False)}
            process = subprocess.Popen([sys.executable, "-m", "uvicorn", "qa_poc.server:create_app", "--factory",
                                       "--port", str(httpx.URL(app_url).port)],
                                       env=env, stdout=server_log, stderr=server_log,
                                       creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            try:
                for _ in range(100):
                    assert process.poll() is None, "Clean bundled-task server stopped during startup"
                    try:
                        if httpx.get(app_url + "/version", timeout=1).is_success:
                            break
                    except httpx.TransportError:
                        pass
                    time.sleep(0.2)
                else:
                    pytest.fail("Clean bundled-task server did not respond")
                with engine.begin() as db:
                    db.execute(text(f"GRANT USAGE ON SCHEMA {schema} TO {verifier}"))
                    db.execute(text(f"GRANT SELECT ON {schema}.tasks TO {verifier}"))
                    db.execute(text(f"GRANT SELECT (digest) ON {schema}.sessions TO {verifier}"))
                for case, launch, fixed in jobs:
                    with engine.begin() as db:
                        db.execute(text("TRUNCATE tasks, sessions, request_logs"))
                    if case != "tasks-session-revocation":
                        with engine.begin() as db:
                            db.execute(text(
                                "INSERT INTO tasks (owner, title, completed, run_id) "
                                "VALUES ('user_a', 'Unrelated sentinel', false, 'sentinel')"))
                    assert launch["approved"] is False
                    launch["approved"] = True
                    if case == "tasks-cross-layer":
                        launch["verification"]["checks"].append({"id": "db-task-count", "layer": "database",
                            "row_count": True, "run_marker": True, "schema_name": schema,
                            "table": "tasks", "key_column": "run_id", "expected": "one", "depends_on": ["created"]})
                    job = PublicJob.model_validate({"trial": case, "mode": "fixed",
                                                   "launch": launch, "fixed": fixed})
                    report, folder = run_public_job(job, cfg, tmp_path / (case + ".json"))
                    assert report["execution_mode"] == "browser_fixed"
                    assert report["llm_execution"] == "NOT_REQUESTED"
                    assert all(row["outcome"] == "PASS" and row["evidence_refs"]
                               for row in report["assertions"]), case
                    assert report["cleanup"]["browser_sessions"]["outcome"] == "PASS"
                    checks = {row["rule_id"]: row for row in report["assertions"]}
                    if case == "tasks-session-revocation":
                        assert checks["new_session_accepted"]["actual"]["status"] == 200
                        assert checks["old_session_rejected"]["actual"] == {
                            "status": 401, "value": "Session expired or revoked"}
                        with engine.connect() as db:
                            assert db.execute(text("SELECT count(*) FROM sessions")).scalar_one() == 1
                    else:
                        assert backed_removal(folder, report), case
                        reconciliation = load(folder / report["cleanup"]["application_data"]["evidence"])
                        assert reconciliation["records"][0]["delete_status"] == 204
                        with engine.connect() as db:
                            assert db.execute(text("SELECT run_id FROM tasks")).scalars().all() == ["sentinel"]
                    if case == "tasks-reload-created":
                        assert backed_reload(folder, report, "reloaded")
                    if case in {"tasks-cross-layer", "tasks-edit-delete"}:
                        assert checks["api_title"]["actual"]["value"] == checks["db_title"]["actual"]
                        assert checks["api_completed"]["actual"]["value"] is checks["db_completed"]["actual"] is False
                    if case == "tasks-ownership":
                        assert "No tasks shown." in checks["other_ready"]["actual"]
                with engine.connect() as db:
                    sentinel = db.execute(text("SELECT id FROM tasks WHERE run_id='sentinel'")).scalar_one()
                verify_normal_logout(cfg, app_url, schema, engine, tmp_path)
                with httpx.Client(base_url=app_url, trust_env=False) as client:
                    client.post("/api/login", json={"username": "user_a", "password": cfg.password("user_a")}).raise_for_status()
                    assert client.delete(f"/api/tasks/{sentinel}", headers={"If-Match": '"stale"'}).status_code == 412
                    assert client.get(f"/api/tasks/{sentinel}").status_code == 200
            finally:
                process.terminate()
                process.wait(timeout=10)
    finally:
        with engine.begin() as db:
            db.execute(text(f"DROP SCHEMA {schema} CASCADE"))
        engine.dispose()


def verify_normal_logout(cfg, url, schema, engine, tmp_path):
    with httpx.Client(base_url=url, trust_env=False) as separate:
        separate.post("/api/login", json={"username": "user_a", "password": cfg.password("user_a")}).raise_for_status()
    with engine.connect() as db:
        initial = set(db.execute(text("SELECT digest FROM sessions")).scalars())
    workflow = plan(url, [
        step("logged_in", "Your tasks", ["fill", "submit", "wait"], needs_login=True, session="member"),
        step("signed_out", "Sign in", ["submit", "wait"], session="member", depends_on=["logged_in"]),
    ], sessions=["member"])
    fixed = [{"step": name, "action": action, "label": label, "data_key": data}
             for name, actions in [
                 ("logged_in", [("fill", "Username", "username"), ("fill", "Password", "password"),
                                ("submit", "Sign in", ""), ("wait", "", ""), ("check", "", "")]),
                 ("signed_out", [("submit", "Sign out", ""), ("wait", "", ""), ("check", "", "")])]
             for action, label, data in actions]
    verification = {"database_url_env": "QA_VERIFIER_TASK_DB_URL", "checks": [{
        "id": "signed-out-access", "layer": "api", "path": "/api/tasks", "session": "member",
        "status": 401, "status_only": True, "expected": 401, "depends_on": ["signed_out"],
    }, {
        "id": "logout-session-store", "layer": "database", "row_count": True, "expected": "zero",
        "schema_name": schema, "table": "sessions", "key_column": "digest", "depends_on": ["signed_out"],
        "session_audit": {"session": "member", "login_check": "logged_in", "logout_check": "signed_out",
                          "storage_key": "sha256", "cookie_name": "qa_session", "cookie_path": "/api/tasks"},
    }]}
    job = PublicJob.model_validate({"trial": "task-normal-logout", "mode": "fixed", "fixed": fixed, "launch": {
        "approved": True, "plan": workflow.model_dump(), "verification": verification,
        "credentials": {"member": {"username": "QA_BROWSER_TASK_A_USER", "password": "QA_BROWSER_TASK_A_PASSWORD"}},
    }})
    report, folder = run_public_job(job, cfg, tmp_path / "normal-logout.json")
    assert [row["outcome"] for row in report["assertions"]] == ["PASS", "PASS", "PASS", "PASS"]
    assert report["assertions"][-2]["actual"] == {"status": 401}
    assert report["assertions"][-1]["actual"] == {"before": "one", "after": "zero", "method": "read_only_session_store",
                                                "session": "member", "browser_credential_removed": True}
    assert report["cleanup"]["browser_sessions"]["server_session_revocation"] == "SESSION_STORE_ROW_REMOVED"
    assert report["cleanup"]["application_data"]["outcome"] == "UNRESOLVED"
    assert report["cleanup"]["application_data"]["authorized_post_attempts"] == 2
    persisted = load(folder / "db_evidence/deep_logout-session-store.json")
    assert persisted["observed"] == report["assertions"][-1]["actual"]
    with engine.connect() as db:
        assert set(db.execute(text("SELECT digest FROM sessions")).scalars()) == initial
    for file in (folder / "report.json", folder / "db_evidence/deep_logout-session-store.json"):
        content = file.read_text(encoding="utf-8")
        assert not any(digest in content for digest in initial)
