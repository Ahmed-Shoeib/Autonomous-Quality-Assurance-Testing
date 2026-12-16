"""Shared preflight for the bundled task deployment."""
import json

import httpx
from sqlalchemy import create_engine, text

from .builds import digest


def verify_deployment(cfg, expected_version=""):
    source = cfg.app_source.resolve()
    try:
        manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
        actual_digest = digest(source)
    except (OSError, ValueError) as exc:
        raise ValueError("Select an intact prepared source folder with manifest.json") from exc
    if not isinstance(manifest, dict) or not all(manifest.get(key) for key in ("app_version", "source_commit", "source_digest")) or actual_digest != manifest["source_digest"]:
        raise ValueError("Select an intact prepared source folder with manifest.json")
    if expected_version and expected_version not in (manifest["source_commit"], manifest["app_version"], manifest["source_digest"]):
        raise ValueError("Expected version does not match the selected source folder")
    api_url = cfg.api_url or cfg.app_url
    headers = {cfg.api_auth_header: cfg.api_auth_value.get_secret_value()} if cfg.api_auth_value.get_secret_value() else {}
    with httpx.Client(timeout=5, headers=headers) as client:
        response = client.get(cfg.app_url + "/version")
        response.raise_for_status()
        if response.json() != manifest:
            raise ValueError("Website deployment and source version do not match")
        response = client.get(cfg.api_spec_url or api_url + "/openapi.json")
        response.raise_for_status()
        paths = response.json().get("paths", {})
        if not {"/api/login", "/api/tasks", "/api/tasks/{task_id}"}.issubset(paths):
            raise ValueError("API specification does not support the selected task lifecycle workflow")
        response = client.get(api_url + "/version")
        response.raise_for_status()
        if response.json() != manifest:
            raise ValueError("API deployment and source version do not match")
    for field in ("test_database_url", "agent_state_database_url", "verifier_database_url"):
        engine = create_engine(getattr(cfg, field).get_secret_value(), connect_args={"connect_timeout": 5})
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                if field == "verifier_database_url":
                    if conn.execute(text("SHOW default_transaction_read_only")).scalar_one() != "on":
                        raise ValueError("Verifier connection must use a read-only role")
                    conn.execute(text("SELECT id FROM tasks LIMIT 1"))
        finally:
            engine.dispose()
    return manifest
