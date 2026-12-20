"""Isolated runner. Secrets arrive on stdin, never in process arguments or files."""
import json
from pathlib import Path
import sys
import threading
import time
from .cli import run_one
from .config import ModelBrowserSettings, Settings
from .dashboard_workflows import BrowserLaunch


def main():
    payload = json.loads(sys.stdin.readline())
    settings = payload["settings"]
    is_browser = payload.get("kind") == "browser"
    cfg = ModelBrowserSettings(**settings) if is_browser else Settings(**settings)
    control = Path(settings["live_stream_dir"])
    finished = threading.Event()
    def heartbeat():
        while not finished.is_set():
            (control / "worker.json").write_text(json.dumps({"status": "RUNNING", "heartbeat": time.time()}), encoding="utf-8")
            finished.wait(1)
    thread = threading.Thread(target=heartbeat, daemon=True)
    thread.start()
    status = {"status": "FINISHED"}
    try:
        if is_browser:
            from .browser_workflow import run_reviewed_workflow
            launch = BrowserLaunch.model_validate(payload["launch"])
            run_reviewed_workflow(cfg, launch.plan, credentials=launch.resolve_credentials(),
                                  verification=launch.verification, run_id=settings["dashboard_run_id"],
                                  live_stream_dir=control)
        else:
            run_one(cfg, payload["mode"])
    except Exception as exc:
        # Errors before the run lifecycle must survive child exit. Messages may
        # contain local settings, so retain only the type and safe OS metadata.
        status = {"status": "FAILED", "error_type": type(exc).__name__}
        if isinstance(exc, OSError):
            status["errno"] = exc.errno
        raise
    finally:
        try:
            folder = cfg.runs_dir / settings["dashboard_run_id"]
            if (folder / "report.json").is_file():
                from .report_delivery import deliver_report
                deliver_report(control, folder, cfg.browsers_path)
        finally:
            finished.set()
            thread.join(timeout=2)
            (control / "worker.json").write_text(json.dumps({**status, "heartbeat": time.time()}), encoding="utf-8")


if __name__ == "__main__":
    main()
