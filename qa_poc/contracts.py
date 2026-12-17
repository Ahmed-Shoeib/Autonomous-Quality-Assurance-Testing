"""Data shared by planners, target adapters and evidence reporting."""
from enum import Enum
from typing import Literal

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Capability(str, Enum):
    BROWSER = "browser"
    API = "api"
    AUTHENTICATION = "authentication"
    DATABASE = "database"
    SOURCE = "source"


class TargetProfile(Contract):
    url: AnyHttpUrl
    adapter: Literal["browser", "task"] = "browser"

    @field_validator("url")
    @classmethod
    def reject_embedded_credentials(cls, url):
        if url.username is not None or url.password is not None:
            raise ValueError("Use a URL without embedded credentials")
        return url


class TestObjective(Contract):
    description: str = Field(min_length=1)
    expected_outcomes: list[str] = Field(default_factory=list)
    test_data: dict[str, str] = Field(default_factory=dict)


class AssertionSpec(Contract):
    rule_id: str = Field(min_length=1)
    workflow_id: str = Field(min_length=1)
    expected: JsonValue
    observation_field: Literal["status", "title", "visible_text"] | None = None
    depends_on: tuple[str, ...] = ()
    required_capabilities: frozenset[Capability] = frozenset()
    test_role: str | None = None


class TestPlan(Contract):
    objective: TestObjective
    assertions: list[AssertionSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def ordered_dependencies(self):
        seen = set()
        for spec in self.assertions:
            if spec.rule_id in seen:
                raise ValueError(f"Duplicate assertion ID: {spec.rule_id}")
            missing = set(spec.depends_on) - seen
            if missing:
                raise ValueError(f"{spec.rule_id} requires earlier assertions: {', '.join(sorted(missing))}")
            seen.add(spec.rule_id)
        return self


class PageControl(Contract):
    ref: str
    role: str
    label: str
    disabled: bool = False
    filled: bool | None = None
    checked: bool | None = None
    selected: str | None = None
    options: list[str] = Field(default_factory=list)
    input_type: str = ""


class PageObservation(Contract):
    url: AnyHttpUrl
    status: int
    title: str
    visible_text: str
    status_text: str = ""
    controls: list[PageControl] = Field(default_factory=list)


class EvidenceRecord(Contract):
    action_id: str
    kind: str
    artifact: str
    captured_at: str
