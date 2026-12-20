"""Generate the five unapproved Practice Test Automation job candidates."""
import argparse
from pathlib import Path

from qa_poc.evaluation_release import PUBLIC_CASES
from qa_poc.experiments import PublicJob, write

JAVA_ROWS = [["Java"]] * 6
ENROLLMENT_ROWS = [[str(value)] for value in (1365, 2207, 2667, 6678, 8254, 10705, 14762, 16452, 64284)]


def check(id, field, expected, trigger=None, label=None, role=None, follows=()):
    readiness = {"conditions": [{"kind": "loading_complete"}], "timeout_ms": 3000}
    actions = ["check"]
    if trigger:
        readiness.update(after_action=trigger, after_control={"name": label, "role": role})
        actions.insert(0, trigger)
    return {"id": id, "goal": f"Verify {id.replace('_', ' ')}", "field": field, "expected": expected,
            "match": "equals", "actions": actions, "readiness": readiness, "depends_on": follows}


def drafts():
    for case, url in PUBLIC_CASES.items():
        credentials = {}
        data = {}
        login = case in {"login-success", "invalid-username", "invalid-password"}
        if login:
            credentials["default"] = {
                "username": "QA_BROWSER_PRACTICE_WRONG_USERNAME" if case == "invalid-username" else "QA_BROWSER_PRACTICE_USERNAME",
                "password": "QA_BROWSER_PRACTICE_WRONG_PASSWORD" if case == "invalid-password" else "QA_BROWSER_PRACTICE_PASSWORD",
            }
            fixed = [{"step": "login_result", "action": "fill", "label": field.title(), "data_key": field}
                     for field in ("username", "password")]
            fixed.append({"step": "login_result", "action": "submit", "label": "Submit", "role": "button"})
            if case == "login-success":
                steps = [check("login_result", "url", "https://practicetestautomation.com/logged-in-successfully/",
                               "submit", "Submit", "button"),
                         check("confirmation", "visible_text", "successfully logged in", follows=["login_result"]),
                         check("logout_control", "visible_control", "Log out", follows=["login_result"])]
                steps[1]["match"] = "contains"
            else:
                error = "Your username is invalid!" if case == "invalid-username" else "Your password is invalid!"
                steps = [check("login_result", "visible_text", error, "submit", "Submit", "button")]
                steps[0]["match"] = "contains"
                steps[0]["readiness"]["conditions"].append(
                    {"kind": "stable_result", "field": "visible_text", "quiet_ms": 350})
            steps[0]["needs_login"] = True
            steps[0]["actions"].insert(0, "fill")
        else:
            is_filter = case == "java-filter"
            trigger, label, role = ("toggle", "Java", "radio") if is_filter else ("select", "Sort by:", "combobox")
            steps = [check("table_result", "table_rows", JAVA_ROWS if is_filter else ENROLLMENT_ROWS, trigger, label, role)]
            steps[0]["table"] = {"columns": ["Language" if is_filter else "Enrollments"], "max_rows": 20}
            steps[0]["readiness"]["conditions"].append({"kind": "stable_result", "field": "table_rows", "quiet_ms": 350})
            if not is_filter:
                data["sort_key"] = "Enrollments"
            fixed = [{"step": "table_result", "action": trigger, "label": label, "role": role,
                      "data_key": "" if is_filter else "sort_key"}]
        approved = {"approved": True, "name": f"Public practice QA · {case}", "credentials": credentials, "plan": {
            "request": {"target": {"url": url}, "allow_submit": login, "objective": {
                "description": f"Verify the documented {case.replace('-', ' ')} practice behavior",
                "expected_outcomes": [step["goal"] for step in steps], "test_data": data}},
            "steps": steps, "requirements": [{"id": step["id"], "outcome_index": i, "check_ids": [step["id"]]}
                                             for i, step in enumerate(steps)]}}
        job = PublicJob.model_validate({"mode": "fixed", "trial": case, "launch": approved, "fixed": fixed})
        candidate = job.model_dump(mode="json")
        candidate["launch"]["approved"] = False
        yield case, candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    for case, candidate in drafts():
        write(args.output / f"{case}.json", candidate)


if __name__ == "__main__":
    main()
