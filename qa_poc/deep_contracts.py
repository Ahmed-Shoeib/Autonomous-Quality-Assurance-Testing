"""Operator-reviewed configuration for functional verification."""
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import Field, JsonValue, field_validator, model_validator

from .contracts import Contract

Identifier = Annotated[str, Field(pattern=r"^[A-Za-z_][A-Za-z_0-9]{0,62}$")]
CheckId = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]{1,60}$")]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
ValuePath = list[str | int]


def endpoint(value: str, *, item=False) -> str:
    parsed = urlsplit(value)
    suffix = value.replace("{id}", "", 1) if item else value
    if (not value.startswith("/") or value.startswith("//") or parsed.netloc or parsed.query or parsed.fragment
            or any(c in "%\\{}" or ord(c) <= 32 for c in suffix)
            or any(part in {".", ".."} for part in value.split("/"))
            or (item and value.count("{id}") != 1)):
        raise ValueError("Provide a plain origin-relative path with only the approved item placeholder")
    return value


class CheckBase(Contract):
    id: CheckId
    expected: JsonValue
    match: Literal["equals", "contains"] = "equals"
    depends_on: list[CheckId] = Field(default_factory=list)


class ApiCheck(CheckBase):
    layer: Literal["api"] = "api"
    path: str
    item: bool = False
    session: Identifier | None = None
    status: int = Field(default=200, ge=100, le=599)
    status_only: bool = False
    field: ValuePath = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_path(self):
        endpoint(self.path, item=self.item)
        return self


class DatabaseCheck(CheckBase):
    layer: Literal["database"] = "database"
    schema_name: Identifier = "public"
    table: Identifier
    key_column: Identifier
    key: str | int | None = None
    column: Identifier


class ResourcePolicy(Contract):
    submit_path: str
    marker_alias: Identifier = "marker"
    marker_in_header: bool = False
    lookup_path: str
    lookup_parameter: Identifier
    items: ValuePath = Field(default_factory=list)
    id_field: Identifier
    owner_field: Identifier
    item_path: str
    remove: bool = False

    @field_validator("submit_path", "lookup_path")
    @classmethod
    def validate_path(cls, value):
        return endpoint(value)

    @field_validator("marker_alias")
    @classmethod
    def separate_identity(cls, value):
        if value in {"username", "password"}:
            raise ValueError("The business marker must use a separate test data alias")
        return value

    @field_validator("item_path")
    @classmethod
    def validate_item(cls, value):
        return endpoint(value, item=True)


class SourceProfile(Contract):
    root: str
    version_path: str
    manifest_sha256: Digest
    hints: dict[CheckId, Identifier]

    @field_validator("version_path")
    @classmethod
    def validate_path(cls, value):
        return endpoint(value)


class VerificationProfile(Contract):
    checks: list[Annotated[ApiCheck | DatabaseCheck, Field(discriminator="layer")]] = Field(default_factory=list, max_length=24)
    api_token_env: Identifier | None = None
    api_session: Identifier | None = None
    database_url_env: Identifier | None = None
    openapi_path: str | None = None
    replay_failures: bool = False
    resources: ResourcePolicy | None = None
    source: SourceProfile | None = None

    def browser_sessions(self):
        return {name for name in (self.api_session, *(check.session for check in self.checks
                if isinstance(check, ApiCheck))) if name}

    @field_validator("openapi_path")
    @classmethod
    def validate_path(cls, value):
        return endpoint(value) if value is not None else None

    @model_validator(mode="after")
    def validate_connections(self):
        if self.api_token_env and self.browser_sessions():
            raise ValueError("Choose either browser-session API access or a verifier bearer token")
        if self.source and self.browser_sessions():
            raise ValueError("Source verification requires a session-independent endpoint")
        if self.source and not self.replay_failures:
            raise ValueError("Source diagnosis requires failure replay")
        for check in self.checks:
            if isinstance(check, DatabaseCheck) and not self.database_url_env:
                raise ValueError("Database checks require a dedicated verifier URL reference")
            if (isinstance(check, ApiCheck) and check.item or
                    isinstance(check, DatabaseCheck) and check.key is None) and not self.resources:
                raise ValueError("A run-owned entity check requires resource tracking")
        return self


class SourceFile(Contract):
    path: str
    sha256: Digest
    literal: str = Field(min_length=1, max_length=120)


class SourceManifest(Contract):
    version: str = Field(min_length=1, max_length=160)
    files: dict[Identifier, SourceFile] = Field(min_length=1, max_length=20)
