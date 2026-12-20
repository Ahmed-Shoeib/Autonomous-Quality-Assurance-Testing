import json
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from qa_poc import browser_workflow
from qa_poc.contracts import IssueCategory, SpecialistDecisionTrace
from qa_poc.dashboard_workflows import BrowserLaunch
from qa_poc.deep_contracts import VerificationProfile
from qa_poc.deep_verification import compile_reviewed_plan
from qa_poc.evaluators import save_evidence
from qa_poc.runner import BudgetExpired, run_workflow
from qa_poc.schemas import Blackboard
from qa_poc.storage import FileStore
from qa_poc.workflow_contracts import ReviewedWorkflow


def workflow_payload():
    return {
        "request": {"target": {"url": "http://127.0.0.1:8200"},
                    "objective": {"description": "Verify eligibility", "expected_outcomes": ["Ready", "HTTP 200"]}},
        "steps": [{"id": "screen", "goal": "Read the screen", "expected": "Ready", "actions": ["check"]}],
    }


def mappings():
    return [{"id": "visible", "outcome_index": 0, "check_ids": ["screen"]},
            {"id": "http", "outcome_index": 1, "check_ids": ["status"]}]


def profile(**updates):
    return VerificationProfile.model_validate({"checks": [
        {"layer": "api", "id": "status", "path": "/health", "status_only": True,
         "expected": 200, "depends_on": ["screen"], **updates}]})


@pytest.mark.parametrize("invalid", [
    [],
    [{"id": "visible", "outcome_index": 0, "check_ids": ["screen"]}],
    [*mappings(), {"id": "third", "outcome_index": 1, "check_ids": ["screen"]}],
    [mappings()[0], {"id": "visible", "outcome_index": 1, "check_ids": ["status"]}],
    [mappings()[0], {"id": "http", "outcome_index": 1, "check_ids": ["status", "status"]}],
    [mappings()[0], {"id": "http", "outcome_index": 1, "unsupported_reason": " "}],
    [mappings()[0], {"id": "http", "outcome_index": 1, "check_ids": ["status"], "unsupported_reason": "Unavailable"}],
])
def test_rejects_incomplete_or_ambiguous_requirement_maps(invalid):
    with pytest.raises(ValidationError):
        ReviewedWorkflow.model_validate({**workflow_payload(), "requirements": invalid})


@pytest.mark.parametrize("dependency", [["missing"], ["status"], ["screen", "screen"]])
def test_rejects_invalid_verification_dependencies(dependency):
    reviewed = ReviewedWorkflow.model_validate({**workflow_payload(), "requirements": mappings()})
    with pytest.raises(ValidationError):
        BrowserLaunch(plan=reviewed, approved=True, verification=profile(depends_on=dependency))


def test_maps_checks_across_the_two_layers_at_approval():
    reviewed = ReviewedWorkflow.model_validate({**workflow_payload(), "requirements": mappings()})
    with pytest.raises(ValidationError, match="references unknown checks"):
        BrowserLaunch(plan=reviewed, approved=True)
    launch = BrowserLaunch(plan=reviewed, approved=True, verification=profile())
    compiled = compile_reviewed_plan(launch.plan, launch.verification)
    assert [spec.rule_id for spec in compiled.assertions] == ["screen", "status"]
    assert compiled.requirements == reviewed.requirements


def test_direct_runner_rejects_bad_mapping_before_constructing_model(monkeypatch):
    reviewed = ReviewedWorkflow.model_validate({**workflow_payload(), "requirements": mappings()})

    def model_should_not_start(_):
        pytest.fail("Invalid coverage should stop before provider initialization")

    monkeypatch.setattr(browser_workflow, "ModelActions", model_should_not_start)
    with pytest.raises(ValidationError, match="references unknown checks"):
        browser_workflow.run_reviewed_workflow(None, reviewed)


@pytest.mark.parametrize(("mode", "expected_execution", "expected_objective"), [
    ("legacy", "FINISHED", "UNMAPPED"),
    ("all_pass", "FINISHED", "PASS"),
    ("unsupported", "FINISHED", "UNTESTED"),
    ("missing_evidence", "FINISHED", "INCONCLUSIVE"),
    ("provider_block", "BLOCKED", "FAIL"),
    ("cancel", "CANCELLED", "BLOCKED"),
])
def test_report_keeps_coverage_separate_from_execution(tmp_path, mode, expected_execution, expected_objective):
    payload = workflow_payload()
    verification = profile()
    if mode != "legacy":
        payload["requirements"] = mappings()
    if mode == "unsupported":
        payload["requirements"][1] = {"id": "http", "outcome_index": 1, "unsupported_reason": "No API access"}
        verification = None
    reviewed = ReviewedWorkflow.model_validate(payload)
    board = Blackboard(run_id="run_123456abcdef", mode="browser_scripted")
    board.register_plan(compile_reviewed_plan(reviewed, verification))
    store = FileStore(tmp_path, board)

    def execute(_):
        if mode == "cancel":
            raise BudgetExpired("Stopped by user", category=IssueCategory.CANCELLATION, code="user_cancelled")
        board.capabilities.update(spec for rule in board.assertion_specs.values() for spec in rule.required_capabilities)
        ref = save_evidence(board, store, "browser_evidence", "s1", {"title": "Not ready" if mode == "provider_block" else "Ready"})
        board.record_assertion("screen", mode != "provider_block", "Ready", "result", [ref], "s1")
        if mode == "provider_block":
            raise BudgetExpired("Provider quota", category=IssueCategory.PROVIDER, code="provider_quota")
        if verification is not None:
            refs = ["api_evidence/missing.json"] if mode == "missing_evidence" else [
                save_evidence(board, store, "api_evidence", "s2", {"observed": {"status": 200}})]
            board.record_assertion("status", True, 200, 200, refs, "s2")

    adapter = SimpleNamespace(setup=lambda: None, cleanup=lambda: {"outcome": "PASS"})
    report, _ = run_workflow(board, store, lambda: adapter, execute, browser_headless=True)
    assert report["execution_status"] == expected_execution
    assert report["objective_outcome"] == expected_objective
    if mode == "legacy":
        assert report["requirement_coverage"] == {"status": "unmapped", "requirements": []}
        assert "requirements" not in reviewed.model_dump()
    if mode == "provider_block":
        assert report["assertions"][0]["outcome"] == "FAIL"
        assert report["assertions"][1]["outcome"] == "BLOCKED"
        assert report["first_failure"]["category"] == "application_mismatch"
        assert report["stopping_issue"]["category"] == "provider"
        assert report["stop_reason"] == "Provider quota"
        assert report["bug_candidates"][0]["evidence_level"] == "OBSERVED_MISMATCH"
    if mode == "missing_evidence":
        assert any(issue["code"] == "assertion_evidence_unavailable" and issue["check_id"] == "status"
                   for issue in report["issues"])
    if mode == "cancel":
        assert report["first_failure"] is None
        assert report["stopping_issue"]["category"] == "cancellation"


def test_specialist_traces_distinguish_model_and_deterministic_work(tmp_path):
    store = FileStore(tmp_path, Blackboard(run_id="run_123456abcdef", mode="browser_llm"),
                      secret_values=("fixture-secret",))
    base = {"role": "ui_explorer", "check_id": "screen", "action_id": "s1", "allowed_operations": ["check"]}
    with pytest.raises(ValidationError):
        SpecialistDecisionTrace(**base, source="deterministic", provider_call_id="id")
    with pytest.raises(ValidationError):
        SpecialistDecisionTrace(**base, source="model", selected_operation="submit")
    store.record_decision(SpecialistDecisionTrace(
        **base, source="model", provider_call_id="safe-id", selected_operation="check",
        evidence_refs=["browser_evidence/fixture-secret.json"]))
    trace = json.loads((store.folder / "specialist_decisions.jsonl").read_text())
    assert trace["provider_call_id"] == "safe-id"
    assert trace["evidence_refs"] == ["browser_evidence/[REDACTED].json"]
