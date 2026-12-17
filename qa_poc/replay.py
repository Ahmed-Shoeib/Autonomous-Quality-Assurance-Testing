"""Replay reviewed read-only browser actions in clean browser contexts."""
from playwright.sync_api import Error

from .browser_actions import FunctionalBrowser, RecoverableAction
from .evaluators import matches, observation_ready, save_evidence
from .runner import BudgetExpired
from .storage import redact
from .workflow_contracts import BrowserAction


def replay_browser(origin, plan, rule):
    steps = {step.id: step for step in plan.steps}
    target = steps[rule]
    prior = set(list(steps)[:list(steps).index(rule) + 1])
    recorded = [event for event in origin.replay_actions if event["step"] in prior]
    attempt = {"starting_state": "Fresh browser contexts at the reviewed start URL",
               "steps": [], "outcome": "INCONCLUSIVE"}
    if any(event["action"] == "submit" for event in recorded) or any(steps[id].needs_login for id in prior):
        return {**attempt, "reason": "Replay would repeat a submission or require authenticated state"}
    if len(recorded) > 36:
        return {**attempt, "reason": "Replay action limit exceeded"}
    replay = FunctionalBrowser(origin.config, origin.target, origin.board, origin.store, plan.request.sessions, {})
    replay.deadline = origin.deadline
    replay.browser = origin.browser
    contexts = []
    try:
        for session in plan.request.sessions:
            context = replay.browser.new_context(accept_downloads=False, service_workers="block",
                                   locale=origin.config.browser_locale)
            contexts.append(context)
            context.route("**/*", replay.route_request)
            replay.sessions[session] = context.new_page()
        for event in recorded:
            replay.session(event["session"])
            observation = replay.inspect()
            control = event["control"]
            ref = ""
            if control:
                candidates = [item.ref for item in observation.controls
                              if all(getattr(item, key) == value for key, value in control.items())]
                if not control["label"] or len(candidates) != 1:
                    raise RecoverableAction("Recorded control could not be uniquely resolved")
                ref, = candidates
            action = BrowserAction(action=event["action"], ref=ref, data_key=event["data_key"], checked=event["checked"])
            step = steps[event["step"]]
            if action.action == "wait" and step.gate:
                replay.perform(action, plan.request.objective.test_data,
                               step.gate.value, step.gate.field, step.gate.match)
            else:
                replay.perform(action, plan.request.objective.test_data, step.expected, step.field, step.match)
            attempt["steps"].append(f"{action.action} in {event['session']}")
        replay.session(target.session)
        observation = redact(replay.inspect().model_dump(mode="json"), origin.store.secret_values)
        ref = save_evidence(origin.board, origin.store, "browser_evidence", f"replay_{rule}", observation)
        if not observation_ready(target, observation):
            return {**attempt, "reason": "Reviewed readiness gate was not reached", "observation_ref": ref}
        actual = observation[target.field]
        original = origin.board.assertions[rule].actual
        confirmed = not matches(target.expected, actual, target.match) and matches(original, actual, "equals")
        return {**attempt, "outcome": "REPRODUCED" if confirmed else "NOT_REPRODUCED",
                "actual": actual, "observation_ref": ref}
    except (Error, RecoverableAction, BudgetExpired) as exc:
        return {**attempt, "reason": type(exc).__name__}
    finally:
        for context in contexts:
            context.close()
