"""Generate unapproved public development drafts from first-party fixture behavior.

The outputs still require human approval and an evaluator assignment. This tool
never reads truth or starts a browser. Keep it out of the deployment runner.
"""
import argparse
from pathlib import Path

from qa_poc.experiments import PublicJob, load, write

DAY = "2030-03-15"
LIBRARY_ACCOUNT = {"member": {"username": "QA_BROWSER_LIBRARY_USER", "password": "QA_BROWSER_LIBRARY_PASSWORD"}}


def case_step(id, expected, actions, *, path=None, status=False, **fields):
    result = {"id": id, "goal": fields.pop("goal", expected), "expected": expected,
              "actions": list(dict.fromkeys(action[0] for action in actions)), **fields}
    if path:
        result["gate"] = {"field": "path", "value": path}
    if status:
        result["gate"] = {"field": "status_text", "match": "nonempty"}
    fixed = [dict(step=id, action=row[0], label=row[1] if len(row) > 1 else "",
                  data_key=row[2] if len(row) > 2 else "") for row in actions]
    return result, fixed


CHECK = ("check",)
WAIT = ("wait",)
HOME_FORM = ("click", "Reserve a book")
RESERVE = ("submit", "Confirm reservation")
NOTEBOOK = ("click", "Add notebook")
QUANTITY = ("select", "Notebook quantity", "quantity")
REVIEW = ("submit", "Review booking")
REFERENCE = ("fill", "Test reference", "marker")


def library():
    form = [case_step("form", "Book reservation", [HOME_FORM, CHECK], path="/reservation")]
    reservation = [HOME_FORM, ("fill", "Reader name", "reader")]
    login = [case_step("member", "Library member welcome",
                       [("click", "Member sign in"), ("fill", "Member ID", "username"),
                        ("fill", "PIN", "password"), ("submit", "Enter library"), CHECK],
                       path="/login", needs_login=True, session="member"),
             case_step("guest", "Signed out", [("click", "Session state"), CHECK], path="/session",
                       session="guest", depends_on=["member"])]
    return {
        "library-reservation-form": (form, {}),
        "library-branch-choice": ([case_step("branch", "Pickup branch: North",
                                    [*reservation, ("select", "Pickup branch", "branch"), RESERVE, CHECK],
                                    path="/reserve")], {"reader": "Fixture Reader", "branch": "North"}),
        "library-reminder": ([case_step("reminder", "Reminder: enabled",
                               [*reservation, ("toggle", "Send reminder"), RESERVE, CHECK],
                               path="/reserve")], {"reader": "Fixture Reader"}),
        "library-required-name": ([case_step("required", "Reader name is required",
                                    [HOME_FORM, RESERVE, CHECK], status=True)], {}),
        "library-session-isolation": (login, {}),
    }


def shopping():
    return {
        "shopping-filtered": ([case_step("stock", "In stock products",
                                [("click", "Show stock"), WAIT, CHECK], status=True)], {}),
        "shopping-sort": ([case_step("sort", "Notebook, Pencil case, Satchel",
                            [("click", "Sort by price"), CHECK])], {}),
        "shopping-add": ([case_step("add", "Notebook quantity: 1", [NOTEBOOK, CHECK])], {}),
        "shopping-quantity": ([case_step("quantity", "Notebook quantity: 2",
                                [NOTEBOOK, QUANTITY, CHECK])], {"quantity": "2"}),
        "shopping-reload": ([case_step("set_quantity", "Notebook quantity: 2", [NOTEBOOK, QUANTITY, CHECK]),
                             case_step("reload", "Notebook quantity: 2", [("reload",), CHECK],
                                       depends_on=["set_quantity"])], {"quantity": "2"}),
    }


def booking():
    lookup = ("click", "Check availability")
    # The clean fixture's default already equals DAY. Use a different date as the reviewed start transition.
    choose_date = [("fill", "Booking date", "early"), ("fill", "Booking date", "date"), CHECK]
    review = case_step("review", f"Review booking for {DAY}", [REFERENCE, REVIEW, CHECK], path="/review")
    return {
        "booking-choose-date": ([case_step("date", f"Selected date: {DAY}", choose_date, status=True)],
                                {"early": "2030-03-14", "date": DAY}),
        "booking-invalid-date": ([case_step("invalid", "Date is outside the booking window",
                                   [("fill", "Booking date", "early"), lookup, WAIT, CHECK],
                                   goal="Check availability for the earlier test date")], {"early": "2030-03-14"}),
        "booking-delayed-availability": ([case_step("availability", "Slots available",
                                           [lookup, WAIT, CHECK], status=True)], {}),
        "booking-review": ([review], {"marker": "fixture-review"}),
        "booking-cross-layer-cleanup": ([review, case_step("booked", f"Booking confirmed: {DAY}",
                                         [("submit", "Place booking"), CHECK], path="/reserve",
                                         depends_on=["review"])], {"marker": "fixture-reservation"}),
    }


TASK_TITLE = "Phase E sample task"
EDIT_TITLE = "Phase E revised task"
TASK_ACCOUNTS = {name: {"username": f"QA_BROWSER_TASK_{identity}_USER",
                       "password": f"QA_BROWSER_TASK_{identity}_PASSWORD"}
                 for name, identity in (("member", "A"), ("old", "A"), ("other", "B"))}
TASK_RESOURCES = {"submit_path": "/api/tasks", "marker_in_header": True,
                  "lookup_path": "/api/tasks", "lookup_parameter": "run_id",
                  "id_field": "id", "owner_field": "run_id", "item_path": "/api/tasks/{id}", "remove": True}


def task_cases():
    def login(id, session, after=(), expected="Your tasks"):
        return case_step(id, expected, [("fill", "Username", "username"),
                         ("fill", "Password", "password"), ("submit", "Sign in"), WAIT, CHECK],
                         status=True, needs_login=True, session=session, depends_on=after)

    ready = login("member_ready", "member")
    created = case_step("created", f"{TASK_TITLE} - incomplete",
                        [("fill", "Task title", "title"), ("submit", "Create task"), WAIT, CHECK],
                        status=True, session="member", depends_on=["member_ready"])
    reload = case_step("reloaded", f"{TASK_TITLE} - incomplete", [("reload",), WAIT, CHECK],
                       status=True, session="member", depends_on=["created"])
    edited = case_step("edited", f"{EDIT_TITLE} - incomplete",
                        [("fill", f"Title for {TASK_TITLE}", "revised"),
                         ("submit", f"Save {TASK_TITLE}"), WAIT, CHECK],
                        status=True, session="member", depends_on=["created"])
    revoke = case_step("revoked", "Other sessions signed out", [("submit", "Sign out other sessions"), WAIT, CHECK],
                       session="member", depends_on=["member_ready"])
    return {
        "tasks-session-revocation": ([login("old_ready", "old"),
                                       login("member_ready", "member", ["old_ready"]), revoke], {}),
        "tasks-reload-created": ([ready, created, reload], {"title": TASK_TITLE}),
        "tasks-cross-layer": ([ready, created], {"title": TASK_TITLE}),
        "tasks-ownership": ([ready, created, login("other_ready", "other", ["created"], "No tasks shown.")],
                            {"title": TASK_TITLE}),
        "tasks-edit-delete": ([ready, created, edited], {"title": TASK_TITLE, "revised": EDIT_TITLE}),
    }


def task_verification(case):
    if case == "tasks-session-revocation":
        return {"checks": [
            {"id": "new_session_accepted", "layer": "api", "path": "/api/tasks", "session": "member",
             "expected": [], "depends_on": ["revoked"]},
            {"id": "old_session_rejected", "layer": "api", "path": "/api/tasks", "session": "old",
             "status": 401, "field": ["detail"], "expected": "Session expired or revoked", "depends_on": ["revoked"]},
        ]}
    profile = {"api_session": "member", "resources": TASK_RESOURCES}
    if case in {"tasks-cross-layer", "tasks-edit-delete"}:
        dependency, title = ("edited", EDIT_TITLE) if case == "tasks-edit-delete" else ("created", TASK_TITLE)
        profile["database_url_env"] = "QA_VERIFIER_TASK_DB_URL"
        checks = []
        for column, value in (("title", title), ("completed", False)):
            checks.extend([
                {"id": f"api_{column}", "layer": "api", "path": "/api/tasks/{id}", "item": True,
                 "field": [column], "expected": value, "depends_on": [dependency]},
                {"id": f"db_{column}", "layer": "database", "table": "tasks", "key_column": "id",
                 "column": column, "expected": value, "depends_on": [f"api_{column}"]},
            ])
        profile["checks"] = checks
    return profile


def drafts(matrix, urls, booking_profile, task_schema="public", *, upgrade_coverage=False):
    definitions = {**library(), **shopping(), **booking()}
    if urls.get("tasks"):
        definitions.update(task_cases())
    cases = {case["id"]: (target["id"], case) for target in matrix["targets"] for case in target["cases"]}
    for key, (steps, data) in definitions.items():
        target, case = cases[key]
        plan, fixed = zip(*steps, strict=True)
        names = list(dict.fromkeys(step.get("session", "default") for step in plan))
        if not urls.get(target):
            continue
        launch = {"name": "Reviewed functional QA", "approved": True, "plan": {
            "request": {"target": {"url": urls[target]}, "sessions": names,
                        "allow_submit": any("submit" in step["actions"] for step in plan),
                        "objective": {"description": case["objective"], "test_data": data,
                                      "expected_outcomes": [step["expected"] for step in plan]}},
            "steps": list(plan),
        }}
        if target == "tasks":
            launch["credentials"] = {name: TASK_ACCOUNTS[name] for name in names}
            launch["verification"] = task_verification(key)
            for check in launch["verification"].get("checks", []):
                if check["layer"] == "database":
                    check["schema_name"] = task_schema
        if key == "library-session-isolation":
            launch["credentials"] = LIBRARY_ACCOUNT
        if key == "booking-cross-layer-cleanup":
            launch["verification"] = booking_profile
        if upgrade_coverage:
            requirements = [{"id": row["id"], "outcome_index": index, "check_ids": [row["id"]]}
                            for index, row in enumerate(plan)]
            requirements[-1]["check_ids"].extend(
                check["id"] for check in (launch.get("verification") or {}).get("checks", []))
            launch["plan"]["requirements"] = requirements
        script = [action for group in fixed for action in group]
        validated = PublicJob.model_validate({"trial": "draft", "mode": "fixed", "launch": launch, "fixed": script})
        result = validated.launch.model_dump(mode="json")
        result["approved"] = False
        yield key, result, script


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", type=Path, default=Path("docs/phase-e-matrix.json"))
    for target in ("tasks", "library", "shopping", "booking"):
        parser.add_argument(f"--{target}-url")
    parser.add_argument("--booking-profile", type=Path)
    parser.add_argument("--task-schema", default="public")
    parser.add_argument("--upgrade-coverage", action="store_true",
                        help="Map browser and configured deep checks for version-two candidate review")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    urls = {key: getattr(args, key + "_url") for key in ("tasks", "library", "shopping", "booking")}
    if not any(urls.values()) or bool(urls["booking"]) != bool(args.booking_profile):
        parser.error("Supply at least one target URL and a public profile with the booking URL")
    items = list(drafts(load(args.matrix), urls, load(args.booking_profile) if args.booking_profile else None,
                        args.task_schema, upgrade_coverage=args.upgrade_coverage))
    args.output.mkdir(parents=True)
    for case, launch, script in items:
        write(args.output / (case + ".json"), {"launch": launch, "fixed_review_only": script})
    print(f"Wrote {len(items)} unapproved draft plans.")


if __name__ == "__main__":
    main()
