import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4
import httpx
from sqlalchemy import create_engine, text
from .baseline import run_baseline
from .builds import build
from .config import BrowserSettings, ModelBrowserSettings, Settings, model_api_key
from .schemas import Blackboard
from .runner import run_workflow
from .storage import Store
from .task_adapter import TaskAdapter, register_task_plan


def run_one(cfg, mode):
    if mode == "llm" and (not model_api_key(cfg) or cfg.llm_model in ("", "YOUR_MODEL_ID")):
        raise ValueError("Actual LLM agent execution is pending. Configure LLM_PROVIDER, LLM_MODEL and GROQ_API_KEY or LLM_API_KEY; use --mode baseline to verify real tools without a model.")
    board = Blackboard(run_id=cfg.dashboard_run_id or "run_" + uuid4().hex[:12], mode=mode)
    register_task_plan(board, cfg.workflow)
    store = Store(cfg, board, initialize=False)

    def execute(tools):
        if mode == "baseline":
            run_baseline(tools)
        elif mode == "random":
            from .random_baseline import run_random
            run_random(tools, cfg.random_seed)
        else:
            from .agents import Team
            Team(cfg, tools).run()

    return run_workflow(board, store, lambda: TaskAdapter(cfg, board, store), execute,
                        browser_headless=cfg.browser_headless)


def evaluate(cfg, mode, repeats):
    evaluation_id = "evaluation_" + uuid4().hex[:10]
    folder = cfg.runs_dir / evaluation_id
    folder.mkdir(parents=True)
    from .browser_workflow import retry_settings
    from .experiments import write
    results = [{"case": kind, "repetition": repetition + 1, "execution_mode": mode,
                "status": "PLANNED", "seed": cfg.random_seed + repetition, "assertions": {}, "cleanup": None}
               for repetition in range(repeats) for kind in ("clean", "visibility", "ownership")]
    summary = {"evaluation_id": evaluation_id, "mode": mode,
               "actual_llm_execution": "ATTEMPTED" if mode == "llm" else "NOT_REQUESTED",
               "results": results, "agent_layout": cfg.agent_layout,
               "settings": retry_settings(cfg),
               "limits": {"actions": cfg.max_actions, "seconds": cfg.max_seconds, "model_tokens": cfg.max_model_tokens}}
    comparison = folder / "comparison.json"
    write(comparison, summary)
    for row in results:
        row["status"] = "STARTED"
        write(comparison, summary)
        started = time.monotonic()
        try:
            evaluate_task_case(cfg, mode, evaluation_id, folder, row)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
            row.update(status="RUNNER_ERROR", error_type=type(exc).__name__)
        except KeyboardInterrupt:
            row.update(status="INTERRUPTED")
            raise
        finally:
            row["elapsed_seconds"] = round(time.monotonic() - started, 3)
            write(comparison, summary)
    print(f"Comparison: {folder / 'comparison.json'}")
    return summary


def evaluate_task_case(cfg, mode, evaluation_id, folder, row):
    kind, repetition = row["case"], row["repetition"]
    source = build(kind, Path(".local/builds") / evaluation_id / f"{repetition - 1}_{kind}").resolve()
    env = dict(os.environ, APP_SOURCE=str(source))
    # Serialize deployments against the same application and agent stores.
    app_url = httpx.URL(cfg.app_url)
    log_path = folder / f"server_{repetition - 1}_{kind}.log"
    with log_path.open("w", encoding="utf-8") as output:
        process = subprocess.Popen([sys.executable, "-m", "uvicorn", "qa_poc.server:create_app", "--factory",
            "--host", str(app_url.host), "--port", str(app_url.port or 80)], env=env, stdout=output, stderr=output,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        try:
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError("Backend failed to start; see the evaluator server log")
                try:
                    response = httpx.get(cfg.app_url + "/version", timeout=1)
                    if response.status_code == 200:
                        expected = json.loads((source / "manifest.json").read_text())
                        if response.json() != expected:
                            raise RuntimeError("Port already serves a different application")
                        break
                except httpx.TransportError:
                    pass
                time.sleep(0.2)
            else:
                raise RuntimeError("Backend startup timed out")
            print(f"\nEvaluator case={kind} repetition={repetition}; label is not passed to agents", flush=True)
            result, report_folder = run_one(cfg.model_copy(update={"app_source": source, "random_seed": row["seed"]}), mode)
            row.update(status="REPORTED", run_id=result["run_id"],
                       assertions={c["rule_id"]: c["outcome"] for c in result["assertions"]},
                       failures=[b["rule_id"] for b in result["bug_candidates"]],
                       cleanup=result["cleanup"]["outcome"], report=str(report_folder / "report.json"),
                       budgets_used=result["budgets_used"])
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def run_exit_code(result):
    if (result["cleanup"]["outcome"] != "PASS"
            or result["stop_reason"].startswith("Setup/run blocked")
            or any(check["outcome"] in ("BLOCKED", "INCONCLUSIVE") for check in result["assertions"])):
        return 2
    return int(any(check["outcome"] == "FAIL" for check in result["assertions"]))


def main():
    parser = argparse.ArgumentParser(description="Cooperative QA PoC; real tools with explicit baseline/LLM modes")
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("build")
    prepare.add_argument("kind", choices=("clean", "visibility", "ownership"))
    prepare.add_argument("--output", type=Path)
    observe = commands.add_parser("observe", help="Run a browser-only observation and title assertion")
    observe.add_argument("--url", required=True)
    observe.add_argument("--objective", required=True)
    observe.add_argument("--expect-title", required=True)
    draft = commands.add_parser("plan-browser", help="Generate a browser plan for review")
    draft.add_argument("request", type=Path)
    draft.add_argument("output", type=Path)
    execute_browser = commands.add_parser("run-browser", help="Execute a reviewed browser plan")
    execute_browser.add_argument("plan", type=Path)
    execute_browser.add_argument("--approve", action="store_true", required=True,
                                 help="Confirm that the plan and test target have been reviewed")
    execute_browser.add_argument("--credentials", type=Path,
                                 help="Optional JSON mapping session names to username/password environment variable names")
    execute_browser.add_argument("--verification", type=Path, help="Optional reviewed API, database, replay and cleanup profile")
    commands.add_parser("doctor")
    commands.add_parser("serve")
    dashboard = commands.add_parser("dashboard", help="Open the local QA control dashboard")
    dashboard.add_argument("--port", type=int, default=8080)
    view_report = commands.add_parser("report", help="Print the most recent saved report, or select one run")
    view_report.add_argument("--run-id")
    for name in ("run", "evaluate"):
        command = commands.add_parser(name)
        command.add_argument("--mode", choices=("llm", "baseline", "random"), default="llm")
        command.add_argument("--agent-layout", choices=("specialists", "single"), help="Task agent experiment arm")
        browser_options = command.add_mutually_exclusive_group()
        browser_options.add_argument("--headed", dest="browser_headless", action="store_false", help="Watch browser actions live")
        browser_options.add_argument("--headless", dest="browser_headless", action="store_true", help="Hide browser windows")
        command.set_defaults(browser_headless=None)
        if name == "evaluate":
            command.add_argument("--repeats", type=int, default=1)
    args = parser.parse_args()
    try:
        if args.command == "build":
            print(build(args.kind, args.output or Path(".local/builds") / args.kind))
            return
        if args.command == "dashboard":
            import uvicorn
            uvicorn.run("qa_poc.dashboard:create_app", factory=True, host="127.0.0.1", port=args.port)
            return
        if args.command == "observe":
            from .browser_adapter import observe_target
            from .contracts import TargetProfile
            result, _ = observe_target(BrowserSettings(), TargetProfile(url=args.url),
                                       args.objective, args.expect_title)
            raise SystemExit(run_exit_code(result))
        if args.command in {"plan-browser", "run-browser"}:
            from .browser_workflow import draft_workflow, run_reviewed_workflow
            from .workflow_contracts import ReviewedWorkflow, WorkflowRequest
            browser_cfg = ModelBrowserSettings()
            if args.command == "plan-browser":
                draft_workflow(browser_cfg, WorkflowRequest.model_validate_json(args.request.read_text(encoding="utf-8")),
                               args.output)
                print(f"Review the plan before execution: {args.output}")
                return
            credentials = {}
            if args.credentials:
                refs = json.loads(args.credentials.read_text(encoding="utf-8"))
                for session, aliases in refs.items():
                    if set(aliases) != {"username", "password"} or any(not os.getenv(name) for name in aliases.values()):
                        raise ValueError("Each credential mapping requires two configured environment variable names")
                    credentials[session] = {alias: os.environ[name] for alias, name in aliases.items()}
            plan = ReviewedWorkflow.model_validate_json(args.plan.read_text(encoding="utf-8"))
            from .deep_contracts import VerificationProfile
            verification = (VerificationProfile.model_validate_json(args.verification.read_text(encoding="utf-8"))
                            if args.verification else None)
            result, _ = run_reviewed_workflow(browser_cfg, plan, credentials=credentials, verification=verification)
            raise SystemExit(run_exit_code(result))
        if args.command == "report":
            from .report_pdf import ensure_pdf
            cfg = BrowserSettings()
            if args.run_id:
                folder = (cfg.runs_dir / args.run_id).resolve()
                if folder.parent != cfg.runs_dir.resolve():
                    raise ValueError("Run ID must name a direct run folder")
                path = folder / "report.json"
            else:
                candidates = list(cfg.runs_dir.glob("run_*/report.json"))
                if not candidates:
                    raise ValueError("No saved reports yet")
                path = max(candidates, key=lambda p: p.stat().st_mtime)
            if not path.is_file():
                raise ValueError("Report not found for the selected run")
            result = json.loads(path.read_text(encoding="utf-8"))
            try:
                pdf = ensure_pdf(path.parent, cfg.browsers_path, result)
            except (OSError, subprocess.SubprocessError):
                raise ValueError("Could not generate the PDF. Check your local Chromium installation.") from None
            print(f"Report: {pdf.resolve()}", flush=True)
            return
        cfg = Settings()
        if getattr(args, "agent_layout", None):
            if args.mode != "llm":
                raise ValueError("Agent layout applies to model-driven task runs")
            cfg = cfg.model_copy(update={"agent_layout": args.agent_layout})
        if getattr(args, "browser_headless", None) is not None:
            cfg = cfg.model_copy(update={"browser_headless": args.browser_headless})
        if args.command == "doctor":
            for label, url in (("application", cfg.test_database_url), ("agent state", cfg.agent_state_database_url), ("read-only verifier", cfg.verifier_database_url)):
                engine = create_engine(url.get_secret_value())
                with engine.connect() as conn:
                    print(f"{label}: PostgreSQL {conn.execute(text('SHOW server_version')).scalar_one()}, database={conn.execute(text('SELECT current_database()')).scalar_one()}")
                engine.dispose()
            print("LLM execution: CONFIGURED, not yet validated" if model_api_key(cfg) else "LLM execution: PENDING_CREDENTIALS")
        elif args.command == "serve":
            import uvicorn
            url = httpx.URL(cfg.app_url)
            uvicorn.run("qa_poc.server:create_app", factory=True, host=str(url.host), port=url.port or 8000)
        elif args.command == "run":
            result, _ = run_one(cfg, args.mode)
            exit_code = run_exit_code(result)
            if exit_code:
                raise SystemExit(exit_code)
        else:
            if not 1 <= args.repeats <= 10:
                raise ValueError("Use 1..10 repeats")
            if args.mode == "llm" and not model_api_key(cfg):
                raise ValueError("Actual LLM agent execution pending credentials")
            summary = evaluate(cfg, args.mode, args.repeats)
            if any(r["cleanup"] != "PASS" or any(o in ("BLOCKED", "INCONCLUSIVE") for o in r["assertions"].values()) for r in summary["results"]):
                raise SystemExit(2)
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
