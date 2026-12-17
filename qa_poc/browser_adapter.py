"""Read-only browser observation checkpoint for a configured website."""
import os
from uuid import uuid4

from playwright.sync_api import sync_playwright

from .config import BrowserSettings
from .contracts import AssertionSpec, Capability, EvidenceRecord, PageObservation, TargetProfile, TestObjective, TestPlan
from .runner import run_workflow
from .schemas import Blackboard, now
from .storage import FileStore


class BrowserAdapter:
    def __init__(self, config: BrowserSettings, target: TargetProfile, board: Blackboard, store: FileStore):
        self.config, self.target, self.board, self.store = config, target, board, store
        self.playwright = None
        self.browser = None
        self.page = None

    def open_browser(self):
        # Playwright reads this path when its driver starts.
        key = "PLAYWRIGHT_BROWSERS_PATH"
        previous = os.environ.get(key)
        os.environ[key] = str(self.config.browsers_path.resolve())
        try:
            self.playwright = sync_playwright().start()
        finally:
            if previous is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = previous
        self.browser = self.playwright.chromium.launch(channel="chromium", headless=self.config.browser_headless)
        if self.config.expected_chromium and self.browser.version != self.config.expected_chromium:
            raise ValueError("Chromium version differs from the sealed evaluation")

    def setup(self):
        self.open_browser()
        self.page = self.browser.new_page(accept_downloads=False, service_workers="block")
        self.page.route("**/*", lambda route: route.continue_()
                        if route.request.method in {"GET", "HEAD"} else route.abort())
        self.board.capabilities.add(Capability.BROWSER)

    def observe(self) -> PageObservation:
        timeout = min(30, self.config.max_seconds) * 1000
        response = self.page.goto(str(self.target.url), wait_until="domcontentloaded", timeout=timeout)
        if response is None:
            raise ValueError("The initial page did not return an HTTP response")
        return PageObservation(url=self.page.url, status=response.status, title=self.page.title(),
                               visible_text=self.page.locator("body").inner_text(timeout=timeout)[:4000])

    def run(self):
        observation = self.observe()
        payload = observation.model_dump(mode="json")
        action_id = "initial_observation"
        ref = self.store.write("browser_evidence/initial_observation.json", payload)
        self.board.evidence.append(EvidenceRecord(action_id=action_id, kind="browser",
                                                  artifact=ref, captured_at=now()))
        self.board.observations.append(payload)
        self.store.write("observations.json", self.board.observations)
        for spec in self.board.assertion_specs.values():
            if self.board.unmet_dependencies(spec.rule_id):
                continue
            if spec.observation_field is None:
                raise ValueError(f"No browser observation field for {spec.rule_id}")
            actual = getattr(observation, spec.observation_field)
            self.board.record_assertion(spec.rule_id, actual == spec.expected, spec.expected, actual, [ref], action_id)
        self.board.stop_reason = "Browser observation and eligible assertions completed"

    def cleanup(self):
        try:
            if self.browser is not None:
                self.browser.close()
        finally:
            if self.playwright is not None:
                self.playwright.stop()
        return {"outcome": "PASS", "records": [], "reservations_released": True}


def run_browser_plan(config: BrowserSettings, target: TargetProfile, plan: TestPlan):
    if target.adapter != "browser":
        raise ValueError("A browser target is required")
    board = Blackboard(run_id="run_" + uuid4().hex[:12], mode="browser_observation", target=target)
    board.register_plan(plan)
    store = FileStore(config.runs_dir, board)
    return run_workflow(board, store, lambda: BrowserAdapter(config, target, board, store),
                        lambda adapter: adapter.run(), browser_headless=config.browser_headless)


def observe_target(config: BrowserSettings, target: TargetProfile, objective: str, expected_title: str):
    plan = TestPlan(
        objective=TestObjective(description=objective, expected_outcomes=["HTTP 200", expected_title]),
        assertions=[
            AssertionSpec(rule_id="page_response", workflow_id="browser", expected=200,
                          observation_field="status", required_capabilities={Capability.BROWSER}),
            AssertionSpec(rule_id="page_title", workflow_id="browser", expected=expected_title,
                          observation_field="title", depends_on=("page_response",),
                          required_capabilities={Capability.BROWSER}),
        ],
    )
    return run_browser_plan(config, target, plan)
