import json
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock

import pytest
from sqlalchemy.exc import OperationalError

from qa_poc.builds import build
from qa_poc.cli import run_exit_code, run_one
from qa_poc.config import Settings, model_api_key
from qa_poc.schemas import Blackboard, Decision
from qa_poc.tools import ToolLayer


def local_settings(tmp_path, **overrides):
    values = {
        "test_database_url": "postgresql+psycopg://app@127.0.0.1/qa_app",
        "agent_state_database_url": "postgresql+psycopg://state@127.0.0.1/qa_state",
        "verifier_database_url": "postgresql+psycopg://verifier@127.0.0.1/qa_app",
        "test_user_a_password": "fixture-a",
        "test_user_b_password": "fixture-b",
        "runs_dir": tmp_path / "runs",
    }
    return Settings(**{"_env_file": None, **values, **overrides})


def test_groq_key_from_dotenv(tmp_path, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    config = tmp_path / ".env"
    config.write_text("GROQ_API_KEY=fixture-dotenv", encoding="utf-8")
    settings = local_settings(tmp_path, _env_file=config, llm_provider="groq", llm_api_key="")
    assert model_api_key(settings) == "fixture-dotenv"
    assert model_api_key(settings.model_copy(update={"llm_provider": "openai"})) == ""
    config.unlink()


def test_authentication_rejects_mutation_before_dispatch(tmp_path):
    tools = ToolLayer.__new__(ToolLayer)
    tools.cfg = local_settings(tmp_path, workflow="authentication")
    tools.board = Blackboard(run_id="test", mode="test")
    tools.active_identity = "user_a"
    tools.store = Mock()
    tools.consume = Mock()
    tools.show_status = Mock()
    tools.click_element = Mock()
    decision = Decision(agent="ui_explorer", goal_id="test", tool="click_element",
                        arguments={"testid": "create"}, reason="Fixture proposal")
    assert "click_element" not in tools.permitted_tools("ui_explorer")
    assert not tools.execute(decision).ok
    tools.click_element.assert_not_called()


def test_run_finalizes_when_state_database_unavailable(tmp_path, monkeypatch):
    def fail(_store):
        raise OperationalError("connect", {}, RuntimeError("fixture"))

    monkeypatch.setattr("qa_poc.cli.Store.connect", fail)
    result, folder = run_one(local_settings(tmp_path), "baseline")
    assert run_exit_code(result) == 2
    assert result["cleanup"]["outcome"] == "NOT_REQUIRED"
    assert {check["outcome"] for check in result["assertions"]} == {"BLOCKED"}
    assert json.loads((folder / "report.json").read_text())["stop_reason"] == result["stop_reason"]
    assert "RUNNING" not in (folder / "report.md").read_text()


@pytest.mark.parametrize(("check", "cleanup", "code"), [
    ("PASS", "PASS", 0),
    ("FAIL", "PASS", 1),
    ("FAIL", "INCONCLUSIVE", 2),
    ("BLOCKED", "PASS", 2),
    ("INCONCLUSIVE", "PASS", 2),
])
def test_cli_run_exit_codes(check, cleanup, code):
    result = {"assertions": [{"outcome": check}], "cleanup": {"outcome": cleanup}, "stop_reason": ""}
    assert run_exit_code(result) == code


def test_cleanup_records_failed_revocation():
    result = ToolLayer._cleanup_session("browser:user_a", lambda: SimpleNamespace(status=503))
    assert result == {"session": "browser:user_a", "revoked_or_absent": False, "status": 503}

def test_runner_rejects_wrong_deployment_before_browser_or_login(tmp_path, monkeypatch):
    source = build("clean", tmp_path / "source")
    cfg = local_settings(tmp_path, app_source=source)
    response = Mock()
    response.json.return_value = {"app_version": "different"}
    client = MagicMock()
    client.return_value.__enter__.return_value.get.return_value = response
    monkeypatch.setattr("qa_poc.preflight.httpx.Client", client)
    monkeypatch.setattr("qa_poc.cli.Store.connect", lambda _store: None)
    result, folder = run_one(cfg, "baseline")
    assert run_exit_code(result) == 2
    assert result["source_verified"] is False
    assert "Website deployment and source version do not match" in (folder / "errors.jsonl").read_text()
    assert not (folder / "run_manifest.json").exists()
