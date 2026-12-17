import json
from .schemas import Check, Outcome
from .storage import redact


def report(board, store, cleanup):
    for rule in board.target_rules:
        spec = board.assertion_spec(rule)
        if rule not in board.assertions:
            unmet = board.unmet_dependencies(rule)
            board.assertions[rule] = Check(rule_id=rule, workflow_id=spec.workflow_id,
                outcome=Outcome.BLOCKED if "setup" in board.stop_reason.lower() or unmet else Outcome.INCONCLUSIVE,
                expected=spec.expected, actual={"reason": board.stop_reason or "Not exercised",
                    **({"dependencies": unmet} if unmet else {})})
    bugs = []
    for rule in board.failures:
        diagnosis = board.diagnoses.get(rule, {})
        related_refs = list(board.assertions[rule].evidence_refs)
        for event in board.action_history:
            args = event["proposal"]["arguments"]
            if (args.get("rule_id") == rule or args.get("task_id") in board.cleanup_records
                    or event["result"]["action_id"] == board.assertions[rule].action_id):
                related_refs.extend(event["result"]["evidence_refs"])
        bugs.append({"run_id": board.run_id, "workflow_id": board.assertions[rule].workflow_id, "rule_id": rule,
            "app_version": board.app_version, "source_commit": board.source_commit,
            "test_role": board.assertion_spec(rule).test_role,
            "assertion": board.assertions[rule].model_dump(mode="json"),
            "behavioral_status": diagnosis.get("behavioral_status", "OBSERVED"),
            "root_cause_status": diagnosis.get("root_cause_status", "UNCONFIRMED"),
            "diagnosis": diagnosis, "evidence_refs": list(dict.fromkeys(related_refs)), "cleanup": cleanup})
    data = {"run_id": board.run_id, "execution_mode": board.mode, "target_rules": board.target_rules,
        "llm_execution": "ATTEMPTED_SEE_TRACE" if board.mode in {"llm", "browser_llm"} else "NOT_REQUESTED",
        "target": board.target.model_dump(mode="json") if board.target else None,
        "objective": board.plan.objective.model_dump(mode="json") if board.plan else None,
        "capabilities": sorted(capability.value for capability in board.capabilities),
        "evidence": [record.model_dump(mode="json") for record in board.evidence],
        "stop_reason": board.stop_reason, "app_version": board.app_version,
        "source_commit": board.source_commit, "source_verified": board.source_verified,
        "assertions": [c.model_dump(mode="json") for c in board.assertions.values()],
        "bug_candidates": bugs, "budgets_used": board.budgets, "cleanup": cleanup,
        "agent_reviews": board.agent_reviews,
        "agent_activity": {role: {**board.agent_status.get(role, {}),
            "executed_actions": sum(e["proposal"]["agent"] == role for e in board.action_history),
            "successful_actions": sum(e["proposal"]["agent"] == role and e["result"]["ok"] for e in board.action_history)}
            for role in ("ui_explorer", "api_explorer", "auth_db_explorer", "diagnosis")},
        "limitations": ["Deterministic baseline cannot establish autonomous model behavior"] if board.mode not in {"llm", "browser_llm"} else ["Bounded exploration does not prove universal correctness"]}
    store.write("assertions.json", data["assertions"])
    store.write("report.json", data)
    lines = [f"# QA run {board.run_id}", "", f"Execution mode: **{board.mode}**. LLM execution: **{data['llm_execution']}**.",
        "", f"Stop: {board.stop_reason}", "", f"Build: `{board.app_version}`; checkout commit: `{board.source_commit}`; source verified: {board.source_verified}.",
        "", "| Workflow | Rule | Outcome |", "| --- | --- | --- |"]
    lines += [f"| {c.workflow_id} | {c.rule_id} | {c.outcome.value} |" for c in board.assertions.values()]
    if board.plan:
        lines += ["", f"Objective: {board.plan.objective.description}"]
    if board.target and board.target.adapter == "browser":
        lines += ["", "## Assertion evidence", ""]
        for check in board.assertions.values():
            lines += [f"- {check.rule_id}: expected {json.dumps(check.expected)}, observed {json.dumps(check.actual)}"]
            lines += [f"  - [{ref}]({ref})" for ref in check.evidence_refs]
    lines += ["", "## Specialist activity", "", "| Agent | Executed tools | Successful tools |", "| --- | --- | --- |"]
    lines += [f"| {role} | {activity['executed_actions']} | {activity['successful_actions']} |" for role, activity in data["agent_activity"].items()]
    review = board.agent_reviews.get("diagnosis", {})
    if review:
        lines += ["", f"Diagnosis evidence review: {'completed' if review.get('completed') else 'incomplete'}.",
                  "", review.get("conclusion", "Final review has not been submitted.")]
    for bug in bugs:
        diagnosis = bug["diagnosis"]
        lines += ["", f"## {bug['rule_id']}", "", f"Behavior: **{bug['behavioral_status']}**. Cause: **{bug['root_cause_status']}**.",
            "", "Expected: " + json.dumps(bug["assertion"]["expected"]), "", "Actual: " + json.dumps(bug["assertion"]["actual"]),
            "", diagnosis.get("explanation", "Diagnosis incomplete; exact cause remains unconfirmed.")]
        for replay in diagnosis.get("replay", []):
            disposition = replay.get("outcome", f"reproduced={replay['reproduced']}")
            lines += ["", f"Replay {replay['attempt']}: {disposition}. Starting state: {replay['starting_state']}.", ""]
            if replay.get("reason"):
                lines += [f"Reason: {replay['reason']}", ""]
            lines += [f"{i}. {step}" for i, step in enumerate(replay["steps"], 1)]
        source = diagnosis.get("source")
        if source:
            lines += ["", f"Source: `{source['file']}` ({source['source_digest'][:16]}).", "", "```text"]
            lines += [f"{row['line']}: {row['text']}" for row in source["lines"]]
            lines += ["```"]
        lines += ["", "Targeted check: " + json.dumps(diagnosis.get("targeted_check")),
                  "", "Uncertainty: " + diagnosis.get("uncertainty", "Diagnosis incomplete"), "", "Evidence:", ""]
        refs = list(dict.fromkeys(bug["evidence_refs"] + diagnosis.get("evidence_refs", [])))
        lines += [f"- [{ref}]({ref})" for ref in refs]
    trace_files = [name for name in ("tool_events.jsonl", "decisions.jsonl", "shared_state.json", "observations.json", "replay_actions.jsonl", "resource_tracking.json")
                   if (store.folder / name).is_file()]
    if sessions := cleanup.get("browser_sessions"):
        lines += ["", f"Browser cleanup: **{sessions['outcome']}**. Contexts opened: {sessions['contexts_opened']}.",
                  f"Server session revocation: **{sessions['server_session_revocation']}**."]
    else:
        lines += ["", f"Cleanup: **{cleanup['outcome']}**. Reservations released: {cleanup['reservations_released']}."]
    if application := cleanup.get("application_data"):
        lines += ["", f"Application data: **{application['outcome']}**. "
                  f"Authorized POST attempts: {application['authorized_post_attempts']}. "
                  f"Removal verified: {application['removal_verified']}."]
        if application.get("evidence"):
            lines += [f"- [Application-data reconciliation]({application['evidence']})"]
    lines += ["", *[f"- [{name}]({name})" for name in trace_files], "", *data["limitations"]]
    (store.folder / "report.md").write_text(redact("\n".join(lines), store.secret_values) + "\n", encoding="utf-8")
    return data
