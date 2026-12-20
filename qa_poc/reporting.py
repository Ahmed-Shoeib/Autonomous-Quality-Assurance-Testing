from .schemas import Check, Outcome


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
    return data
