import json
import os
from pathlib import Path

import pytest

from qa_poc.experiments import GroundTruth, PublicJob, score
from test_phase_c import plan, step


def test_public_job_rejects_ground_truth_and_non_fixed_scripts():
    launch = {"plan": plan("http://127.0.0.1:8200", [step("label", "Ready", ["click"])]).model_dump(),
              "approved": True}
    job = {"trial": "case-A", "mode": "llm", "launch": launch}
    assert PublicJob.model_validate(job).trial == "case-A"
    with pytest.raises(ValueError):
        PublicJob.model_validate({**job, "variant": "seeded"})
    with pytest.raises(ValueError):
        PublicJob.model_validate({**job, "fixed": [{"step": "label", "action": "submit"}]})
    with pytest.raises(ValueError):
        PublicJob.model_validate({**job, "mode": "fixed", "fixed": [{"step": "label", "action": "submit"}]})


def test_offline_scoring_counts_missing_trials_and_requires_evidence(tmp_path):
    manifest_dir = tmp_path / "attempts"
    manifest_dir.mkdir()
    runs = tmp_path / "runs"
    found = runs / "run_000000000001"
    found.mkdir(parents=True)
    (found / "check.json").write_text("{}", encoding="utf-8")
    (found / "report.json").write_text(json.dumps({
        "run_id": found.name, "assertions": [
            {"rule_id": "notice", "outcome": "FAIL", "actual": "Service unavailable", "evidence_refs": ["check.json"]},
            {"rule_id": "cart", "outcome": "PASS", "evidence_refs": []},
        ],
    }), encoding="utf-8")
    (manifest_dir / "done.json").write_text(json.dumps({
        "trial": "case-A", "run_id": found.name, "status": "REPORTED", "mode": "fixed",
    }), encoding="utf-8")
    truth = GroundTruth.model_validate({"trials": [
        {"trial": "case-A", "mode": "fixed", "variant": "seeded", "application": "Shop",
         "expected": {"notice": "FAIL", "cart": "PASS"},
         "failure_signatures": {"notice": {"observed": "unavailable", "match": "contains"}}},
        {"trial": "case-B", "mode": "fixed", "variant": "clean", "application": "Shop",
         "expected": {"cart": "PASS"}},
    ]})
    results = score(truth, manifest_dir, runs)
    assert results["trials"][0]["outcomes"]["cart"] == "UNSUPPORTED_VERDICT"
    assert results["trials"][1]["status"] == "MISSING"
    assert results["by_mode"]["fixed"]["clean_completion"] == 0
    assert results["by_mode"]["fixed"]["defect_recall"] == 1
    truth.trials[0].failure_signatures["notice"].observed = "Another defect"
    unmatched = score(truth, manifest_dir, runs)["by_mode"]["fixed"]
    assert unmatched["defect_recall"] == 0 and unmatched["false_positives"] == 1

@pytest.mark.skipif(os.getenv("QA_INTEGRATION") != "1", reason="Requires Chromium")
@pytest.mark.parametrize(("text", "verdict"), [("In stock products", "PASS"), ("Stock status unavailable", "FAIL"), ("", "INCONCLUSIVE")])
def test_fixed_pilot_waits_for_standalone_button_result(tmp_path, text, verdict):
    from scripts.phase_e_pilot import job_for, shop_fixture
    from qa_poc.config import ModelBrowserSettings
    from qa_poc.experiments import run_public_job

    cfg = ModelBrowserSettings(_env_file=None, runs_dir=tmp_path / "runs",
                               browsers_path=Path(".local/browsers").resolve(), max_seconds=30)
    with shop_fixture(text) as (url, _, _):
        job = job_for("opaque-trial", "fixed", url, "Show stock", "In stock products", True)
        result, _ = run_public_job(job, cfg, tmp_path / "attempt.json")
    assert result["llm_execution"] == "NOT_REQUESTED"
    assert result["assertions"][0]["outcome"] == verdict


def test_sealed_scoring_rechecks_observed_value_and_readiness(tmp_path):
    from qa_poc.experiments import rescore_observations, write
    from scripts.phase_e_pilot import job_for

    job = job_for("blind", "llm", "http://localhost:8000", "Show", "Available", True)
    folder = tmp_path / "browser_evidence"
    folder.mkdir()
    evidence = folder / "check.json"
    report = {"assertions": [{"rule_id": "visible_result", "outcome": "PASS", "actual": "Available",
                              "evidence_refs": ["browser_evidence/check.json"]}]}
    recorded = {"visible_result": "PASS"}
    write(evidence, {"url": "http://localhost:8000", "visible_text": "Inventory failed", "status_text": ""})
    outcomes, _ = rescore_observations(job, tmp_path, report, recorded)
    assert outcomes["visible_result"] == "UNSUPPORTED_VERDICT"
    write(evidence, {"url": "http://localhost:8000", "visible_text": "Inventory failed", "status_text": "Inventory failed"})
    outcomes, actual = rescore_observations(job, tmp_path, report, recorded)
    assert outcomes["visible_result"] == "FAIL" and actual["visible_result"] == "Inventory failed"


def test_random_comparator_can_use_reviewed_javascript_submit():
    from qa_poc.experiments import SeededChooser

    action, _ = SeededChooser(11).choose(None, "auth_db_explorer", {
        "actions": ["submit"], "data_keys": [], "observation": {"controls": [
            {"role": "button", "input_type": "button", "disabled": False, "ref": "g1-0"}
        ]}
    })
    assert action.action == "submit" and action.ref == "g1-0"


def test_score_requires_reload_evidence_and_confirmed_cleanup(tmp_path):
    from qa_poc.experiments import write

    attempts = tmp_path / "attempts"
    attempts.mkdir()
    runs = tmp_path / "runs"
    folder = runs / "run_000000000001"
    (folder / "api_evidence").mkdir(parents=True)
    write(attempts / "trial.json", {"trial": "trial", "mode": "fixed", "run_id": folder.name})
    write(folder / "ready.json", {})
    write(folder / "report.json", {"run_id": folder.name, "assertions": [
        {"rule_id": "reload", "outcome": "PASS", "action_id": "action_0003", "evidence_refs": ["ready.json"]}],
        "cleanup": {"application_data": {"outcome": "REMOVED", "removal_verified": True,
                                         "evidence": "api_evidence/reconciliation.json"}}})
    truth = GroundTruth.model_validate({"trials": [{"trial": "trial", "mode": "fixed", "application": "fixture",
        "variant": "clean", "expected": {"reload": "PASS"}, "required_reload_step": "reload",
        "require_verified_removal": True}]})
    score_row = lambda: score(truth, attempts, runs)["trials"][0]
    assert score_row()["outcomes"] == {"reload": "UNSUPPORTED_VERDICT"}
    (folder / "tool_events.jsonl").write_text(json.dumps(
        {"proposal": {"goal_id": "reload", "tool": "reload"}, "result": {"ok": True, "action_id": "action_0002"}}
    ) + "\n", encoding="utf-8")
    assert score_row()["required_reload_verified"] is True
    assert score_row()["correct_objective"] is False
    write(folder / "api_evidence" / "reconciliation.json", {
        "outcome": "REMOVED", "records": [{"outcome": "REMOVED", "after_status": 404}]})
    assert score_row()["correct_objective"] is True
