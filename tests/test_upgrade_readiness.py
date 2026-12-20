import json
import os

import pytest

from phase_e_sites import serve
from qa_poc.browser_actions import FunctionalBrowser
from qa_poc.browser_workflow import run_reviewed_workflow
from qa_poc.deep_contracts import VerificationProfile
from qa_poc.evaluators import browser_value, EvidenceUnavailable, observation_ready
from qa_poc.experiments import PublicJob, rescore_observations
from qa_poc.readiness import readiness_signals
from qa_poc.workflow_contracts import ReviewedWorkflow, WorkflowStep
from scripts.phase_e_pilot import shop_fixture
from test_phase_c import Script, action, config

chromium = pytest.mark.skipif(os.getenv("QA_INTEGRATION") != "1", reason="Requires Chromium")


def reviewed(url, *, form=False):
    button = "Save settings" if form else "Show stock"
    expected = [["North", "Saved"]] if form else "In stock products"
    field = "table_rows" if form else "status_text"
    step = {
        "id": "terminal", "goal": "Check the result after the approved interaction",
        "expected": expected, "field": field, "match": "equals",
        "actions": ["fill", "submit", "check"] if form else ["click", "check"],
        "readiness": {
            "after_action": "submit" if form else "click",
            "after_control": {"name": button, "role": "button"},
            "timeout_ms": 1500,
            "conditions": [{"kind": "loading_complete"}, {"kind": "control_enabled", "name": button},
                           {"kind": "stable_result", "field": field, "quiet_ms": 300}],
        },
    }
    if form:
        step["table"] = {"name": "Settings result", "columns": ["Branch", "State"], "max_rows": 3}
    return ReviewedWorkflow.model_validate({
        "request": {"target": {"url": url}, "allow_submit": form, "objective": {
            "description": "Check the terminal outcome", "expected_outcomes": ["Expected result is visible"],
            "test_data": {"branch": "North"} if form else {},
        }},
        "steps": [step], "requirements": [{"id": "terminal_outcome", "outcome_index": 0, "check_ids": ["terminal"]}],
    })


def settings_site(terminal, submissions):
    form = """<!doctype html><title>Settings</title><h1>Settings</h1>
    <form method="post" action="/save"><label>Branch <input name="branch" required></label>
    <button type="submit">Save settings</button></form>"""
    outcome = """<!doctype html><title>Settings</title><h1>Settings result</h1>
    <button disabled>Save settings</button><main aria-busy="true">
    <table><caption>Settings result</caption><thead><tr><th>Branch</th><th>State</th></tr></thead>
    <tbody><tr><td>North</td><td id="state">Saving</td></tr>
    <tr hidden><td>Hidden</td><td>Ignore</td></tr></tbody></table></main>
    <script>
    const terminal = __TERMINAL__;
    if (terminal) {
      setTimeout(() => { document.querySelector('main').setAttribute('aria-busy','false');
        document.querySelector('button').disabled = false; }, 120);
      setTimeout(() => { document.getElementById('state').textContent = terminal; }, 260);
    }
    </script>""".replace("__TERMINAL__", json.dumps(terminal))

    def respond(method, path, query, data, headers):
        if method == "GET" and path == "/":
            return 200, form, {}
        if method == "POST" and path == "/save":
            submissions.append(data)
            return 200, outcome, {}
        return 404, "", {}

    return serve(respond)


@chromium
@pytest.mark.parametrize(("text", "verdict"), [
    ("In stock products", "PASS"), ("Stock status unavailable", "FAIL"), ("", "INCONCLUSIVE"),
])
def test_inventory_compares_wrong_terminal_text_without_waiting_for_pass(tmp_path, text, verdict):
    with shop_fixture(text, readiness_signals=True) as (url, _, _):
        workflow = reviewed(url)
        verification = VerificationProfile(replay_failures=True) if verdict == "FAIL" else None
        report, folder = run_reviewed_workflow(config(tmp_path), workflow, chooser=Script([action("click", "Show stock")]),
                                              verification=verification)
    assert report["objective_outcome"] == verdict
    check = report["assertions"][0]
    data = json.loads((folder / check["evidence_refs"][0]).read_text(encoding="utf-8"))
    assert data["readiness"]["elapsed_ms"] <= 2200
    if verdict == "INCONCLUSIVE":
        issue = report["issues"][0]
        assert issue["code"] == "readiness_timeout" and issue["elapsed_ms"] >= 1400
        assert any("control_disabled" in condition for condition in issue["unmet_conditions"])
        assert data["loading"] is True
    else:
        job = PublicJob.model_validate({"trial": "inventory-readiness", "mode": "llm",
                                       "launch": {"plan": workflow, "approved": True}})
        outcomes, _ = rescore_observations(job, folder, report, {"terminal": verdict})
        assert outcomes["terminal"] == verdict
        assert data["status_text"] == text and observation_ready(workflow.steps[0], data)
        if verdict == "FAIL":
            assert report["bug_candidates"][0]["diagnosis"]["replay"][0]["outcome"] == "REPRODUCED"
        data["readiness"]["trigger"]["action_id"] = "action_0099"
        tampered = "browser_evidence/tampered_trigger.json"
        (folder / tampered).write_text(json.dumps(data), encoding="utf-8")
        copy_of_report = {**report, "assertions": [{**check, "evidence_refs": [tampered]}]}
        outcomes, _ = rescore_observations(job, folder, copy_of_report, {"terminal": verdict})
        assert outcomes["terminal"] == "UNSUPPORTED_VERDICT"


@chromium
@pytest.mark.parametrize(("text", "verdict"), [("Saved", "PASS"), ("Rejected", "FAIL"), ("", "INCONCLUSIVE")])
def test_settings_form_compares_stable_rows_and_submits_only_once(tmp_path, text, verdict):
    submissions = []
    with settings_site(text, submissions) as url:
        workflow = reviewed(url, form=True)
        chooser = Script([action("fill", "Branch", data_key="branch"), action("submit", "Save settings")])
        report, folder = run_reviewed_workflow(config(tmp_path), workflow, chooser=chooser,
                                              verification=VerificationProfile(replay_failures=True))
    assert submissions == [{"branch": ["North"]}] and chooser.calls == 2
    check = report["assertions"][0]
    assert report["objective_outcome"] == verdict
    data = json.loads((folder / check["evidence_refs"][0]).read_text(encoding="utf-8"))
    assert data["table"]["rows"] == [["North", text or "Saving"]]
    if verdict == "FAIL":
        replay = report["bug_candidates"][0]["diagnosis"]["replay"][0]
        assert replay["outcome"] == "INCONCLUSIVE" and "repeat a submission" in replay["reason"]
    if verdict == "INCONCLUSIVE":
        assert report["issues"][0]["code"] == "readiness_timeout"


@chromium
def test_cancellation_during_structured_wait_keeps_observation_and_no_duplicate_post(tmp_path, monkeypatch):
    stop = tmp_path / "stop"
    sample = FunctionalBrowser.readiness_sample

    def observe(browser, step, remaining_seconds):
        observation = sample(browser, step, remaining_seconds)
        if observation.loading:
            stop.touch()
        return observation

    monkeypatch.setattr(FunctionalBrowser, "readiness_sample", observe)
    submissions = []
    with settings_site("", submissions) as url:
        chooser = Script([action("fill", "Branch", data_key="branch"), action("submit", "Save settings")])
        report, folder = run_reviewed_workflow(config(tmp_path, stop_file=stop), reviewed(url, form=True), chooser=chooser)
    assert len(submissions) == 1 and report["execution_status"] == "CANCELLED"
    assert report["stopping_issue"]["code"] == "user_cancelled"
    issue = report["issues"][0]
    data = json.loads((folder / issue["evidence_refs"][0]).read_text(encoding="utf-8"))
    assert issue["code"] == "readiness_interrupted" and data["loading"] is True
    assert data["readiness"]["observation_source"] == "wait"


def test_readiness_proof_requires_the_quiet_interval_and_current_projection():
    step = reviewed("http://127.0.0.1:8200").steps[0]
    final = {"document_ready": True, "loading": False, "status_text": "Incorrect terminal result",
             "controls": [{"label": "Show stock", "role": "button", "disabled": False}]}
    signal = readiness_signals(step.readiness, final)
    trigger = {"action": "click", "control": {"label": "Show stock", "role": "button"}}
    proof = {"trigger": trigger, "samples": [{"ms": 1, "signals": signal}, {"ms": 301, "signals": signal}]}
    assert observation_ready(step, {**final, "readiness": proof})
    assert not observation_ready(step, {**final, "status_text": "New result", "readiness": proof})
    proof["samples"][1]["ms"] = 299
    assert not observation_ready(step, {**final, "readiness": proof})
    proof["samples"] = [proof["samples"][0], {"ms": 150, "signals": ["sample_unavailable"] * 3},
                        {"ms": 301, "signals": signal}]
    assert not observation_ready(step, {**final, "readiness": proof})


def test_rejects_ambiguous_readiness_and_unbounded_table_contracts():
    step = reviewed("http://127.0.0.1:8200", form=True).steps[0].model_dump()
    with pytest.raises(ValueError, match="replaces the legacy gate"):
        WorkflowStep.model_validate({**step, "gate": {"field": "title", "value": "Saved"}})
    with pytest.raises(ValueError, match="projection"):
        WorkflowStep.model_validate({**step, "expected": [["wrong number of columns"]]})
    with pytest.raises(EvidenceUnavailable, match="complete, unambiguous"):
        browser_value(WorkflowStep.model_validate(step), {"table": {"state": "truncated",
                                                                    "rows": [["North", "Saved"]]}})
