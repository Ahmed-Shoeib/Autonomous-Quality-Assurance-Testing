"""Bounded provider-rate-limit recovery; never replays application mutations."""
import re
import time

from .contracts import IssueCategory, RunIssue
from .runner import BudgetExpired


def record_provider_stop(tools, code, terminal=True):
    board = getattr(tools, "board", None)
    if board is not None:
        board.add_issue(RunIssue(category=IssueCategory.PROVIDER, stage="provider", code=code), terminal=terminal)


def retry_delay(exc, attempt):
    response = getattr(exc, "response", None)
    header = response.headers.get("retry-after") if response is not None else None
    if header:
        try:
            return max(0.0, float(header)) + 0.25
        except ValueError:
            pass
    match = re.search(r"try again in\s+(\d+(?:\.\d+)?)\s*s", str(exc), re.I)
    return float(match.group(1)) + 0.25 if match else min(5 * (2 ** attempt), 30)


def invoke_with_backoff(model, messages, cfg, tools, role, *, terminal_provider_failure=True):
    retries = getattr(cfg, "llm_rate_limit_retries", 3)
    max_wait = getattr(cfg, "llm_max_retry_wait_seconds", 60)
    for attempt in range(retries + 1):
        if hasattr(tools, "check_stop"):
            tools.check_stop()
        try:
            return model.invoke(messages, config={"callbacks": []})
        except Exception as exc:
            status = getattr(exc, "status_code", None)
            body = getattr(exc, "body", None)
            error = body.get("error", body) if isinstance(body, dict) else {}
            tool_rejected = (status == 400 and getattr(cfg, "llm_provider", "") == "groq"
                             and isinstance(error, dict) and error.get("code") == "tool_use_failed")
            if tool_rejected or status == 429:
                delay = 1 if tool_rejected else retry_delay(exc, attempt)
            else:
                if isinstance(status, int):
                    tools.store.append("provider_events.jsonl", {
                        "agent": role, "event": "request_rejected", "status": status,
                    })
                record_provider_stop(tools, "provider_request_failed", terminal_provider_failure)
                raise
            deadline = getattr(tools, "deadline", time.monotonic() + cfg.max_seconds)
            event = "tool_generation_rejected" if tool_rejected else "rate_limit_wait"
            blocked_by = None
            if attempt >= retries:
                blocked_by = "retry_count"
            elif delay > max_wait:
                blocked_by = "retry_wait_limit"
            elif time.monotonic() + delay + 2 >= deadline:
                blocked_by = "run_deadline"
            if blocked_by:
                tools.store.append("provider_events.jsonl", {
                    "agent": role, "event": event, "status": status, "retry_exhausted": True,
                    "blocked_by": blocked_by, "wait_seconds": delay,
                })
                if terminal_provider_failure and getattr(tools, "board", None) is not None:
                    reason = "Groq tool generation rejected" if tool_rejected else "Provider rate limit"
                    limit = {"retry_count": "retry count", "retry_wait_limit": "retry wait limit",
                             "run_deadline": "run deadline"}[blocked_by]
                    record_provider_stop(tools, event)
                    raise BudgetExpired(f"{reason}: {limit} reached", category=IssueCategory.PROVIDER,
                                        code=event) from None
                record_provider_stop(tools, event, terminal_provider_failure)
                raise
            tools.store.append("provider_events.jsonl", {"agent": role, "event": event,
                "status": status, "retry": attempt + 1, "wait_seconds": delay})
            reason = "Groq rejected a tool generation" if tool_rejected else "provider rate limit"
            print(f"{role}: {reason}; retry {attempt + 1}/{retries} in {delay:.1f}s", flush=True)
            if hasattr(tools, "show_status"):
                tools.show_status(f"{role}: waiting for model retry")
            # Small slices preserve interruption handling; outer finally performs cleanup.
            wake = time.monotonic() + delay
            while time.monotonic() < wake:
                if hasattr(tools, "check_stop"):
                    tools.check_stop()
                time.sleep(max(0.0, min(1.0, wake - time.monotonic())))
