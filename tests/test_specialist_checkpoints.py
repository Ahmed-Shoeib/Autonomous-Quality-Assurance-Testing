from qa_poc.deep_contracts import VerificationProfile
from qa_poc.deep_verification import action_budget_used, compile_reviewed_plan
from qa_poc.schemas import Blackboard
from qa_poc.workflow_contracts import ReviewedWorkflow
import pytest


def reviewed():
    return ReviewedWorkflow.model_validate({
        "request": {"target": {"url": "https://example.test"}, "objective": {
            "description": "Check the approved stored result and re-open its view",
            "expected_outcomes": ["Stored result is visible when re-opened"],
        }},
        "steps": [
            {"id": "observe", "goal": "Observe initial control", "expected": "Open", "actions": ["check"]},
            {"id": "reopen", "goal": "Re-open the approved result", "expected": "Loaded",
             "actions": ["reload", "check"], "requires_verification": ["verify"]},
        ],
        "requirements": [{"id": "stored", "outcome_index": 0, "check_ids": ["verify", "reopen"]}],
    })


def profile(checkpoint):
    return VerificationProfile.model_validate({"checks": [{
        "id": "verify", "layer": "api", "path": "/result", "expected": True,
        "depends_on": ["observe"], "after_browser_step": checkpoint,
    }]})


def test_reviewed_checkpoint_joins_dependencies_across_layers():
    combined = compile_reviewed_plan(reviewed(), profile("observe"))
    assert [check.rule_id for check in combined.assertions] == ["observe", "verify", "reopen"]
    board = Blackboard(run_id="test", mode="browser_scripted")
    board.register_plan(combined)
    assert board.unmet_dependencies("reopen") == ["verify"]


@pytest.mark.parametrize("checkpoint", ["missing", "reopen", None])
def test_unreachable_checkpoint_rejected_before_execution(checkpoint):
    with pytest.raises(ValueError):
        compile_reviewed_plan(reviewed(), profile(checkpoint))


def test_shared_budget_includes_browser_api_and_database():
    board = Blackboard(run_id="test", mode="browser_scripted",
                       budgets={"actions": 8, "api_requests": 3, "database_reads": 2, "model_tokens": 1500})
    assert action_budget_used(board) == 13



def test_draft_repairs_schema_failure_without_logging_raw_arguments(monkeypatch, tmp_path):
    import json
    from types import SimpleNamespace
    from qa_poc import browser_workflow
    from qa_poc.config import ModelBrowserSettings
    from qa_poc.workflow_contracts import WorkflowDraft

    request = reviewed().request
    try:
        WorkflowDraft.model_validate({"steps": [{"id": "bad", "expected": "private-value"}]})
    except ValueError as exc:
        schema_error = exc
    draft = WorkflowDraft.model_validate({
        "steps": [{"id": "open", "goal": "Verify result after reopening", "expected": "Loaded",
                   "actions": ["reload", "check"]}],
        "requirements": [{"id": "stored", "outcome_index": 0, "check_ids": ["open"]}],
    })
    raw = SimpleNamespace(tool_calls=[{"id": "fixture-call"}], response_metadata={"finish_reason": "tool_calls"},
                          usage_metadata={"input_tokens": 200, "total_tokens": 250})
    replies = iter([{"raw": raw, "parsed": None, "parsing_error": schema_error},
                    {"raw": raw, "parsed": draft, "parsing_error": None}])
    calls = []

    def invoke(messages, **_):
        calls.append(messages)
        return next(replies)

    monkeypatch.setattr(browser_workflow, "structured_model", lambda *_: SimpleNamespace(invoke=invoke))
    log = tmp_path / "draft.trace.json"
    result = browser_workflow.draft_workflow(ModelBrowserSettings(_env_file=None), request, trace_path=log)
    trace = json.loads(log.read_text(encoding="utf-8"))
    assert result.requirements[0].check_ids == ["open"]
    assert len(calls) == 2 and "validation_errors" in calls[1][-1].content
    assert any(item["field"] == "steps.0.goal" for item in trace["attempts"][0]["validation_errors"])
    assert all("private-value" not in call[-1].content for call in calls)
    assert "private-value" not in log.read_text(encoding="utf-8")
