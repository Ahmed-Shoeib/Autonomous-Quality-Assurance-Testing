"""Send one PDF notification for each completed dashboard run."""
import json
import subprocess
from uuid import uuid4

import httpx
from pydantic_settings import BaseSettings, SettingsConfigDict

from . import telegram
from .report_pdf import ensure_pdf


class DeliverySettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="QA_REPORT_", env_file=".env", extra="ignore",
                                      hide_input_in_errors=True)
    channel: str = "telegram"
    include_source: bool = False


def deliver_report(control, folder, browsers_path):
    status_path = control / "report_delivery.json"
    delivery = DeliverySettings()
    enabled = delivery.channel == "telegram"
    channel = "telegram" if enabled else "off"
    try:
        with status_path.open("x", encoding="utf-8") as stream:
            json.dump({"status": "PENDING", "channel": channel}, stream)
    except FileExistsError:
        return  # A previous provider response may have been lost after sending.

    result = {"status": "DISABLED" if channel == "off" else "NOT_CONFIGURED", "channel": channel}
    if enabled:
        settings = telegram.TelegramSettings()
        if settings.ready:
            stage = "pdf"
            try:
                report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
                metadata = json.loads((control / "control.json").read_text(encoding="utf-8"))
                pdf = ensure_pdf(folder, browsers_path, report, metadata.get("project_name") or "QA Studio",
                                 include_source=delivery.include_source)
                stage = channel
                telegram.send_pdf(settings, pdf.read_bytes(), f"qa-report-{folder.name}.pdf")
                result.update(status="ACCEPTED")
            except httpx.HTTPStatusError as error:
                result.update(status="FAILED", stage=stage, http_status=error.response.status_code)
            except (httpx.TransportError, KeyError, IndexError):
                result.update(status="UNCONFIRMED", stage=stage)
            except (OSError, ValueError, subprocess.SubprocessError):
                result.update(status="FAILED", stage=stage)
    temp = status_path.with_name(f".report-delivery.{uuid4().hex}.tmp")
    try:
        temp.write_text(json.dumps(result), encoding="utf-8")
        temp.replace(status_path)
    finally:
        temp.unlink(missing_ok=True)
