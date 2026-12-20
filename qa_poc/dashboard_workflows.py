"""Reviewed browser launch requests for the loopback dashboard."""
import os
from typing import Annotated, Literal

from dotenv import dotenv_values
from pydantic import Field, model_validator

from .deep_contracts import VerificationProfile
from .deep_verification import extend_plan, read_connections
from .workflow_contracts import Contract, ReviewedWorkflow

LocalReference = Annotated[str, Field(pattern=r"^QA_(BROWSER|VERIFIER|STAGING)_[A-Z0-9_]+$")]


class SessionReferences(Contract):
    username: LocalReference
    password: LocalReference


def resolve_session_accounts(sessions: dict[str, SessionReferences]) -> dict[str, dict[str, str]]:
    if not sessions:
        return {}
    local = dotenv_values(".env", interpolate=False)
    accounts = {}
    for session, refs in sessions.items():
        account = {}
        for field, name in refs.model_dump().items():
            value = os.environ.get(name, local.get(name))
            if not value:
                raise ValueError(f"Set the test account reference {name} in the dashboard environment or repository .env")
            account[field] = value
        accounts[session] = account
    return accounts


class BrowserLaunch(Contract):
    plan: ReviewedWorkflow
    approved: Literal[True]
    name: str = Field(default="Reviewed browser workflow", min_length=1, max_length=100)
    credentials: dict[str, SessionReferences] = Field(default_factory=dict)
    verification: VerificationProfile | None = None

    @model_validator(mode="after")
    def check_review(self):
        sessions = set(self.plan.request.sessions)
        if not self.credentials.keys() <= sessions:
            raise ValueError("Credentials refer to an undeclared session")
        if any(step.needs_login and step.session not in self.credentials for step in self.plan.steps):
            raise ValueError("Each authentication step needs a configured test account")
        profile = self.verification
        if profile is not None:
            extend_plan(self.plan.assertion_plan(), profile)
            if not profile.browser_sessions() <= self.credentials.keys():
                raise ValueError("Each reviewed API browser session needs a configured test account")
            for name in (profile.api_token_env, profile.database_url_env):
                if name and not name.startswith(("QA_VERIFIER_", "QA_STAGING_")):
                    raise ValueError("Use a local verifier or staging credential reference")
            if profile.resources and not self.plan.request.allow_submit:
                raise ValueError("Resource tracking requires an approved submit workflow")
        return self

    def check_local_references(self):
        self.resolve_credentials()
        if self.verification:
            token, database = read_connections(self.verification)
            if self.verification.api_token_env and not token:
                raise ValueError("The reviewed API token reference is unavailable")
            if self.verification.database_url_env and not database:
                raise ValueError("The reviewed verifier URL reference is unavailable")

    def resolve_credentials(self):
        return resolve_session_accounts(self.credentials)
