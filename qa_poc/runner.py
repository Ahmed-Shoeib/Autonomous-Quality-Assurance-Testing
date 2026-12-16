"""Shared lifecycle for task and browser-only runs."""

from .reporting import report


class BudgetExpired(RuntimeError):
    pass


def run_workflow(board, store, make_adapter, execute, *, browser_headless):
    print(f"Run {board.run_id}; mode={board.mode}; evidence={store.folder}", flush=True)
    report_path = (store.folder / "report.md").resolve()
    report_path.write_text(f"# QA run {board.run_id}\n\nStatus: RUNNING. This is a placeholder; final checks and cleanup are written when the run ends.\n", encoding="utf-8")
    print(f"Report (finalized when run ends): {report_path}", flush=True)
    print(f"Browser: {'hidden' if browser_headless else 'visible'}", flush=True)
    adapter = None
    interrupted = False
    try:
        store.connect()
        adapter = make_adapter()
        adapter.setup()
        execute(adapter)
    except KeyboardInterrupt:
        interrupted = True
        board.stop_reason = "Interrupted by user; cleanup performed"
    except BudgetExpired as exc:
        board.stop_reason = str(exc)
    except Exception as exc:
        board.stop_reason = f"Setup/run blocked: {type(exc).__name__}"
        store.append("errors.jsonl", {"error_type": type(exc).__name__, "stage": "run",
            "message": str(exc) if type(exc) is ValueError else None})
    finally:
        cleanup = {"outcome": "NOT_REQUIRED", "records": [], "reservations_released": True}
        try:
            if adapter is not None:
                cleanup = adapter.cleanup()
        except Exception as exc:
            board.reservations.clear()
            cleanup.update(outcome="INCONCLUSIVE", error_type=type(exc).__name__)
        store.write("cleanup.json", cleanup)
        result = report(board, store, cleanup)
        try:
            store.save()
        except Exception as exc:
            board.stop_reason = f"Setup/run blocked: state persistence failed ({type(exc).__name__})"
            store.append("errors.jsonl", {"error_type": type(exc).__name__, "stage": "state persistence"})
            result = report(board, store, cleanup)
        finally:
            store.close()
    counts = {name: sum(c["outcome"] == name for c in result["assertions"]) for name in ("PASS", "FAIL", "BLOCKED", "INCONCLUSIVE")}
    print("Checks: " + ", ".join(f"{name}={count}" for name, count in counts.items()), flush=True)
    print("Agents: " + ", ".join(f"{role}={activity['executed_actions']} tools"
        for role, activity in result["agent_activity"].items()), flush=True)
    print(f"Stop: {board.stop_reason}; cleanup={cleanup['outcome']}", flush=True)
    print(f"Report: {report_path}", flush=True)
    if interrupted:
        raise KeyboardInterrupt
    return result, store.folder
