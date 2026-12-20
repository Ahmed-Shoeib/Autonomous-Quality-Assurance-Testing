"""Deterministic checks and ownership-verified cleanup for reviewed test targets."""
import json
import os
import re
from urllib.parse import urlsplit

import httpx
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from playwright.sync_api import Error as BrowserError

from .contracts import AssertionSpec, Capability, TestPlan
from .deep_contracts import ApiCheck, DatabaseCheck
from .evaluators import EvidenceUnavailable, matches, save_evidence, value_at
from .schemas import Check, Outcome
from .source_verification import SourceVerifier

RESOURCE_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")


def extend_plan(plan, profile):
    assertions = [*plan.assertions]
    for check in profile.checks:
        expected = check.status if isinstance(check, ApiCheck) and check.status_only else check.expected
        assertions.append(AssertionSpec(rule_id=check.id, workflow_id=check.layer, expected=expected,
                                        depends_on=check.depends_on,
                                        required_capabilities={Capability(check.layer)}))
    result = TestPlan(objective=plan.objective, assertions=assertions)
    if profile.source and not profile.source.hints.keys() <= {spec.rule_id for spec in assertions}:
        raise ValueError("Source hints must reference configured assertions")
    return result


def read_connections(profile):
    return tuple(os.getenv(name, "") if name else "" for name in (profile.api_token_env, profile.database_url_env))


class Support:
    def __init__(self, browser, profile, token, db_url):
        self.browser = browser
        self.profile = profile
        self.board, self.store = browser.board, browser.store
        self.marker = self.board.run_id
        self.business_submissions = 0
        self.owned = {}
        self.client = None
        self.engine = None
        self.source = None
        self.token = token
        self.db_url = db_url

    def setup(self):
        profile, board = self.profile, self.board
        if self.token or not profile.api_token_env:
            url = urlsplit(str(self.browser.target.url))
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
            self.client = httpx.Client(base_url=f"{url.scheme}://{url.netloc}", headers=headers,
                                       follow_redirects=False, trust_env=False, timeout=4)
            board.capabilities.add(Capability.API)
            if profile.source:
                self.source = SourceVerifier(profile.source, self.get_json)
        if self.db_url:
            try:
                url = make_url(self.db_url)
                if url.get_backend_name() == "postgresql":
                    self.engine = create_engine(url, connect_args={"connect_timeout": 4})
                    with self.engine.connect() as connection:
                        self.readonly(connection)
                    board.capabilities.add(Capability.DATABASE)
            except (SQLAlchemyError, EvidenceUnavailable, ValueError):
                # A configured but unavailable verifier blocks DB checks only.
                pass

    @staticmethod
    def readonly(connection):
        connection.execute(text("SET TRANSACTION READ ONLY"))
        connection.execute(text("SET LOCAL statement_timeout = '3000ms'"))
        if connection.execute(text("SHOW default_transaction_read_only")).scalar_one() != "on":
            raise EvidenceUnavailable("Verifier must default to read-only transactions")

    def get_json(self, path, **kwargs):
        status, value, _ = self.read_http(path, **kwargs)
        return status, value

    def session_headers(self, path, session=None):
        name = session or self.profile.api_session
        if not name:
            return {}
        try:
            url = str(self.client.base_url.join(path))
            cookies = self.browser.sessions[name].context.cookies([url])
        except (BrowserError, KeyError) as exc:
            raise EvidenceUnavailable("Reviewed browser session is unavailable") from exc
        # Use cookies only for this validated same-origin request. Never persist them.
        sensitive = tuple(cookie["value"] for cookie in cookies if len(cookie["value"]) >= 16)
        self.store.secret_values = tuple(dict.fromkeys((*self.store.secret_values, *sensitive)))
        value = "; ".join(f'{cookie["name"]}={cookie["value"]}' for cookie in cookies)
        return {"Cookie": value}

    def read_http(self, path, *, session=None, read_body=True, **kwargs):
        if self.client is None:
            raise EvidenceUnavailable("API capability unavailable")
        try:
            with self.client.stream("GET", path, headers=self.session_headers(path, session), **kwargs) as response:
                if not read_body:
                    return response.status_code, None, response.headers.get("etag")
                raw = bytearray()
                for part in response.iter_bytes():
                    raw.extend(part)
                    if len(raw) > 262144:
                        raise EvidenceUnavailable("API response exceeds evidence limit")
                try:
                    value = json.loads(raw)
                except (ValueError, UnicodeError):
                    value = None
                return response.status_code, value, response.headers.get("etag")
        finally:
            self.client.cookies.clear()

    def note_post(self, url):
        policy = self.profile.resources
        if policy and urlsplit(url).path == policy.submit_path:
            self.business_submissions += 1
            self.save_tracking()
            return policy.marker_in_header
        return False

    def save_tracking(self):
        self.store.write("resource_tracking.json", {"run_id": self.marker,
                         "authorized_business_attempts": self.business_submissions,
                         "owned_ids": list(self.owned)})

    def discover(self):
        policy = self.profile.resources
        if not policy or not self.business_submissions:
            return
        status, body = self.get_json(policy.lookup_path, params={policy.lookup_parameter: self.marker})
        if status != 200:
            raise EvidenceUnavailable("Resource lookup failed")
        items = value_at(body, policy.items)
        if not isinstance(items, list) or len(items) > 20:
            raise EvidenceUnavailable("Resource lookup response is not a bounded list")
        for row in items:
            if not isinstance(row, dict) or row.get(policy.owner_field) != self.marker:
                continue
            key = row.get(policy.id_field)
            if type(key) not in (str, int) or not RESOURCE_ID.fullmatch(str(key)):
                raise EvidenceUnavailable("Run-owned resource has an invalid identifier")
            self.owned[str(key)] = key
        self.save_tracking()

    def entity_key(self):
        if len(self.owned) != 1:
            raise EvidenceUnavailable("Exactly one verified run-owned entity is required")
        return next(iter(self.owned.values()))

    def observe(self, check):
        if isinstance(check, ApiCheck):
            path = check.path.replace("{id}", str(self.entity_key())) if check.item else check.path
            if self.profile.openapi_path:
                status, schema = self.get_json(self.profile.openapi_path)
                if status != 200 or not isinstance(value_at(schema, ["paths", check.path, "get"]), dict):
                    raise EvidenceUnavailable("GET operation is missing in the reviewed API schema")
            status, body = self.get_json(path, session=check.session, read_body=not check.status_only)
            if check.status_only:
                return status == check.status, {"status": status}, {"status": check.status}
            if status != check.status:
                return False, {"status": status}, {"status": check.status, "value": check.expected}
            value = value_at(body, check.field)
            return (matches(check.expected, value, check.match),
                    {"status": status, "value": value}, {"status": check.status, "value": check.expected})

        key = self.entity_key() if check.key is None else check.key
        # Identifiers are validated at profile loading. Values are always bound.
        statement = text(f'SELECT "{check.column}" FROM "{check.schema_name}"."{check.table}" '
                         f'WHERE "{check.key_column}" = :key LIMIT 2')
        with self.engine.connect() as connection:
            self.readonly(connection)
            rows = connection.execute(statement, {"key": key}).fetchall()
        if len(rows) != 1:
            raise EvidenceUnavailable("Database selector did not identify exactly one row")
        value = rows[0][0]
        if not isinstance(value, (str, int, float, bool, list, dict, type(None))):
            value = str(value)
        return matches(check.expected, value, check.match), value, check.expected

    def checks_and_diagnosis(self, browser_replay):
        try:
            self.discover()
        except (httpx.HTTPError, EvidenceUnavailable) as exc:
            save_evidence(self.board, self.store, "api_evidence", "resource_lookup",
                          {"outcome": "UNRESOLVED", "error_type": type(exc).__name__})
        check_by_id = {check.id: check for check in self.profile.checks}
        for check in self.profile.checks:
            self.browser.check_stop()
            self.execute_check(check)
        if not self.profile.replay_failures:
            return
        for rule in tuple(self.board.failures)[:3]:
            self.browser.check_stop()
            check = check_by_id.get(rule)
            attempt = self.repeat_check(check) if check else browser_replay(rule)
            self.diagnose(rule, attempt)

    def log_check(self, check, result, ref, *, ok):
        role = "api_explorer" if isinstance(check, ApiCheck) else "auth_db_explorer"
        event = {"proposal": {"agent": role, "goal_id": check.id, "tool": f"verify_{check.layer}",
                              "arguments": {"rule_id": check.id}},
            "result": {"action_id": f"deep_{check.id}", "ok": ok, "evidence_refs": [ref],
                            "observation": {"outcome": result.value}},
                 "tool_call_id": None}
        self.browser.record_tool_event(event)

    def execute_check(self, check):
        board = self.board
        if board.unmet_dependencies(check.id):
            return
        if Capability(check.layer) not in board.capabilities:
            board.assertions[check.id] = Check(rule_id=check.id, workflow_id=check.layer,
                outcome=Outcome.BLOCKED, expected=check.expected, actual={"reason": "Capability unavailable"})
            return
        action_id = f"deep_{check.id}"
        category = "api_evidence" if isinstance(check, ApiCheck) else "db_evidence"
        try:
            passed, actual, expected = self.observe(check)
        except (EvidenceUnavailable, httpx.HTTPError, SQLAlchemyError) as exc:
            reason = str(exc) if isinstance(exc, EvidenceUnavailable) else type(exc).__name__
            ref = save_evidence(board, self.store, category, action_id, {"reason": reason})
            board.assertions[check.id] = Check(rule_id=check.id, workflow_id=check.layer,
                outcome=Outcome.INCONCLUSIVE, expected=check.expected, actual={"reason": reason},
                action_id=action_id, evidence_refs=[ref])
            self.log_check(check, Outcome.INCONCLUSIVE, ref, ok=False)
            return
        evidence = {"expected": expected, "observed": actual, "match": check.match}
        if isinstance(check, ApiCheck):
            evidence.update(method="GET", path=check.path)
            session = check.session or self.profile.api_session
            if session:
                evidence["browser_session"] = session
        ref = save_evidence(board, self.store, category, action_id, evidence)
        result = board.record_assertion(check.id, passed, expected, actual, [ref], action_id)
        self.log_check(check, result.outcome, ref, ok=True)

    def repeat_check(self, check):
        if isinstance(check, ApiCheck) and (check.session or self.profile.api_session):
            return {"outcome": "INCONCLUSIVE", "starting_state": "Fresh read required", "steps": [],
                    "reason": "This check requires its authenticated browser session"}
        try:
            if isinstance(check, ApiCheck):
                self.client.cookies.clear()
            passed, actual, _ = self.observe(check)
            original = self.board.assertions[check.id].actual
            outcome = "REPRODUCED" if not passed and matches(original, actual, "equals") else "NOT_REPRODUCED"
            return {"outcome": outcome, "actual": actual, "starting_state": "Fresh read without browser session",
                    "steps": [f"Repeat configured {check.layer} read"]}
        except (EvidenceUnavailable, httpx.HTTPError, SQLAlchemyError) as exc:
            return {"outcome": "INCONCLUSIVE", "starting_state": "Fresh read without browser session",
                    "steps": [], "reason": type(exc).__name__}

    def diagnose(self, rule, attempt):
        confirmed = attempt["outcome"] == "REPRODUCED"
        attempt = {**attempt, "attempt": 1, "reproduced": confirmed}
        ref = save_evidence(self.board, self.store, "source_evidence", f"replay_{rule}", attempt)
        diagnosis = {"behavioral_status": "CONFIRMED" if confirmed else "OBSERVED",
                     "root_cause_status": "UNCONFIRMED", "replay": [attempt],
                     "evidence_refs": [ref, *([attempt["observation_ref"]] if attempt.get("observation_ref") else [])]}
        if confirmed and self.source:
            try:
                result = self.source.inspect(rule, self.board, self.store)
                if result:
                    source, source_ref = result
                    self.board.capabilities.add(Capability.SOURCE)
                    self.board.source_verified = True
                    self.board.app_version = source["version"]
                    diagnosis.update(source=source, root_cause_status="LIKELY",
                                     explanation="The reproduced mismatch aligns with the reviewed source hint.",
                                     uncertainty="Source is a likely location. Causation has not been independently established.")
                    diagnosis["evidence_refs"].append(source_ref)
            except (EvidenceUnavailable, OSError, ValueError, httpx.HTTPError):
                diagnosis["explanation"] = "Matching source evidence was unavailable."
        self.board.diagnoses[rule] = diagnosis

    def cleanup(self, result):
        try:
            return self.reconcile(result)
        finally:
            if self.engine is not None:
                self.engine.dispose()
            if self.client is not None:
                self.client.close()

    def reconcile(self, result):
        policy = self.profile.resources
        if not policy:
            return result
        details = result["application_data"]
        details["tracked_business_post_attempts"] = self.business_submissions
        if not self.business_submissions:
            # Report scope explicitly. Authentication posts do not establish ownership.
            details["business_records"] = "NO_TRACKED_BUSINESS_SUBMISSION"
            return result
        records = []
        try:
            self.discover()
            for key in self.owned:
                records.append(self.remove_owned(key) if policy.remove else {"id": key, "outcome": "RETAINED"})
        except (EvidenceUnavailable, httpx.HTTPError):
            records.append({"outcome": "UNRESOLVED"})
        if not records or any(row["outcome"] == "UNRESOLVED" for row in records):
            disposition = "UNRESOLVED"
            if policy.remove:
                result["outcome"] = "INCONCLUSIVE"
        else:
            disposition = "REMOVED" if policy.remove else "RETAINED"
        details.update(outcome=disposition, removal_verified=disposition == "REMOVED")
        result["records"] = records
        details["evidence"] = save_evidence(self.board, self.store, "api_evidence", "reconciliation",
                                            {"outcome": disposition, "records": records})
        return result

    def remove_owned(self, key):
        policy = self.profile.resources
        path = policy.item_path.replace("{id}", key)
        status, body, version = self.read_http(path)
        if (status != 200 or not isinstance(body, dict) or body.get(policy.owner_field) != self.marker
                or str(body.get(policy.id_field)) != key or not version
                or not re.fullmatch(r'"[^"\r\n]+"', version)):
            return {"id": key, "outcome": "UNRESOLVED"}
        try:
            # This configured cleanup endpoint must enforce the strong version precondition.
            with self.client.stream("DELETE", path, headers={**self.session_headers(path), "If-Match": version}) as response:
                delete_status = response.status_code
        except httpx.HTTPError:
            delete_status = None
        finally:
            self.client.cookies.clear()
        status, _, _ = self.read_http(path)
        return {"id": key, "outcome": "REMOVED" if status == 404 else "UNRESOLVED",
                "delete_status": delete_status, "after_status": status}
