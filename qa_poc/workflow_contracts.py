"""Reviewed browser workflows and the bounded action interface."""
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, model_validator

from .contracts import AssertionSpec, Capability, Contract, TargetProfile, TestObjective, TestPlan

ActionName = Literal["navigate", "click", "fill", "select", "toggle", "submit", "reload", "wait", "check"]


def origin(url):
    parsed = urlsplit(str(url))
    return parsed.scheme, parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80)


class WorkflowRequest(Contract):
    target: TargetProfile
    objective: TestObjective
    sessions: list[str] = Field(default_factory=lambda: ["default"], min_length=1, max_length=4)
    allow_submit: bool = False
    retain_fixture_data: bool = False

    @model_validator(mode="after")
    def supported_target(self):
        if self.target.adapter != "browser":
            raise ValueError("A browser target is required")
        if len(set(self.sessions)) != len(self.sessions) or any(not name.strip() for name in self.sessions):
            raise ValueError("Session names must be nonempty and unique")
        if self.retain_fixture_data and not self.allow_submit:
            raise ValueError("Fixture retention applies to approved submissions")
        if not self.objective.expected_outcomes:
            raise ValueError("Provide reviewable expected outcomes")
        return self


class ObservationGate(Contract):
    """Reviewer-specified readiness, independent of the asserted result."""
    field: Literal["path", "status_text", "visible_text", "title"]
    match: Literal["equals", "contains", "nonempty"] = "equals"
    value: str = Field(default="", max_length=400)

    @model_validator(mode="after")
    def require_value(self):
        if self.match != "nonempty" and not self.value.strip():
            raise ValueError("A readiness comparison needs a nonempty value")
        return self


class WorkflowStep(Contract):
    id: str = Field(min_length=1, max_length=60, pattern=r"^[a-zA-Z0-9_-]+$")
    goal: str = Field(min_length=1, max_length=400)
    expected: str = Field(min_length=1, max_length=400)
    field: Literal["title", "visible_text", "url"] = "visible_text"
    match: Literal["contains", "equals"] = "contains"
    session: str = "default"
    needs_login: bool = False
    depends_on: tuple[str, ...] = ()
    actions: list[ActionName] = Field(min_length=1, max_length=9)
    gate: ObservationGate | None = None


class WorkflowDraft(Contract):
    steps: list[WorkflowStep] = Field(min_length=1, max_length=12)


class ReviewedWorkflow(Contract):
    request: WorkflowRequest
    steps: list[WorkflowStep] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def validate_steps(self):
        self.assertion_plan()
        for step in self.steps:
            if step.session not in self.request.sessions:
                raise ValueError(f"Unknown session for {step.id}")
            if "check" not in step.actions:
                raise ValueError(f"Step {step.id} needs a check action")
            if "submit" in step.actions and not self.request.allow_submit:
                raise ValueError("Form submission requires explicit approval")
        return self

    def assertion_plan(self):
        return TestPlan(objective=self.request.objective, assertions=[
            AssertionSpec(rule_id=step.id, workflow_id="browser", expected=step.expected,
                          depends_on=step.depends_on,
                          required_capabilities={Capability.BROWSER, Capability.AUTHENTICATION}
                          if step.needs_login else {Capability.BROWSER})
            for step in self.steps
        ])


class BrowserAction(Contract):
    action: ActionName
    ref: str = Field(default="", description="Current control reference for an element action")
    data_key: str = Field(default="", description="Approved data key for fill or select")
    checked: bool = True
