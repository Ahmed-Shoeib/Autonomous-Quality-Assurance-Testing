"""Render a client summary without including internal evidence or test data."""
from collections import Counter
from html import escape
import os
import subprocess
import sys
from uuid import uuid4

from playwright.sync_api import sync_playwright


def ensure_pdf(folder, browsers_path, report, project_name="QA Studio"):
    path = folder / "report.pdf"
    if path.is_file():
        return path
    document = report_document(folder.name, project_name, report)
    output = subprocess.run([sys.executable, "-m", "qa_poc.report_pdf"], input=document.encode("utf-8"),
                            capture_output=True, check=True, timeout=45,
                            env={**os.environ, "PLAYWRIGHT_BROWSERS_PATH": str(browsers_path.resolve())})
    if not output.stdout.startswith(b"%PDF-"):
        raise ValueError("Chromium did not return a PDF")
    temporary = path.with_name(f".report.{uuid4().hex}.tmp")
    try:
        temporary.write_bytes(output.stdout)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


STYLES = """
@page { size: A4; margin: 19mm 17mm; }
body { font: 11pt 'Segoe UI', Arial, sans-serif; color: #223647; }
header { border-bottom: 3px solid #127a61; padding-bottom: 12px; margin-bottom: 16px; }
h1 { margin: 0 0 7px; font-size: 25pt; }
h2 { font-size: 14pt; margin: 18px 0 7px; break-after: avoid; }
p { margin: 6px 0; overflow-wrap: anywhere; }
.reference, .coverage { color: #526773; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th, td { text-align: left; padding: 6px 10px; overflow-wrap: anywhere; border-bottom: 1px solid #dfe9e5; }
th { background: #eaf5ef; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
.summary td { font-size: 18pt; font-weight: 650; }
"""


def report_document(run_id, project_name, report):
    checks = report.get("assertions", [])
    counts = Counter(check.get("outcome") for check in checks)
    outcomes = ("PASS", "FAIL", "BLOCKED", "INCONCLUSIVE")
    headings = "".join(f"<th>{outcome.title()}</th>" for outcome in outcomes)
    totals = "".join(f"<td>{counts[outcome]}</td>" for outcome in outcomes)

    def cells(*values):
        return "<tr>" + "".join(f"<td>{escape(str(value))}</td>" for value in values) + "</tr>"

    def label(value):
        return str(value).replace("_", " ").lower().capitalize()

    def issue_category(issue):
        category = (issue or {}).get("category")
        labels = {
            "application_mismatch": "Application mismatch", "agent_execution": "Agent execution",
            "provider": "Model provider", "configuration_environment": "Configuration or environment",
            "insufficient_evidence": "Insufficient evidence", "cancellation": "Cancellation",
        }
        return labels.get(category, "None recorded")

    coverage = report.get("requirement_coverage") or {}
    run_rows = cells("Execution status", label(report.get("execution_status", "Not recorded")))
    run_rows += cells("Objective outcome", label(report.get("objective_outcome", "Unmapped")))
    run_rows += cells("First failure category", issue_category(report.get("first_failure")))
    run_rows += cells("Final stopping category", issue_category(report.get("stopping_issue")))
    requirement_rows = "".join(cells(row["id"], label(row["outcome"]), len(row.get("check_ids", [])))
                               for row in coverage.get("requirements", []))
    requirement_section = (
        f"<table><thead><tr><th>Requirement</th><th>Outcome</th><th>Linked checks</th></tr></thead>"
        f"<tbody>{requirement_rows}</tbody></table>" if requirement_rows else
        '<p class="coverage">This run has no approved requirement mapping.</p>'
    )
    check_rows = "".join(cells(check.get("rule_id", ""), check.get("workflow_id", ""), check.get("outcome", ""))
                         for check in checks)
    cleanup = report.get("cleanup") or {}
    sessions = cleanup.get("browser_sessions") or {}
    records = cleanup.get("application_data") or {}
    cleanup_rows = cells("Overall", cleanup.get("outcome", "Not reported"))
    if sessions:
        cleanup_rows += cells("Browser sessions", sessions.get("outcome", "Not reported"))
        cleanup_rows += cells("Server session revocation", sessions.get("server_session_revocation", "Not reported"))
    if records:
        cleanup_rows += cells("Application data", records.get("outcome", "Not reported"))
    findings = "".join(cells(finding.get("rule_id", ""),
                             label(finding.get("evidence_level") or finding.get("behavioral_status", "Observed")),
                             label(finding.get("independent_cause", "Not established")))
                       for finding in report.get("bug_candidates", []))
    finding_section = (
        f"<h2>Findings</h2><table><thead><tr><th>Check</th><th>Evidence level</th><th>Independent cause</th></tr></thead>"
        f"<tbody>{findings}</tbody></table>" if findings else ""
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>QA report {escape(run_id)}</title><style>{STYLES}</style>
<header><h1>QA test report</h1><p>{escape(project_name)}</p><p class="reference">Run {escape(run_id)}</p></header>
<table class="summary"><thead><tr>{headings}</tr></thead><tbody><tr>{totals}</tr></tbody></table>
<h2>Run outcome</h2><table><tbody>{run_rows}</tbody></table>
<h2>Requirement coverage</h2>{requirement_section}
<h2>Test results</h2>
<table><thead><tr><th>Check</th><th>Layer</th><th>Outcome</th></tr></thead><tbody>{check_rows}</tbody></table>
{finding_section}
<h2>Cleanup</h2><table><tbody>{cleanup_rows}</tbody></table></html>"""


def main():
    document = sys.stdin.buffer.read().decode("utf-8")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chromium", headless=True)
        try:
            page = browser.new_page(java_script_enabled=False)
            page.route("**/*", lambda request: request.abort())
            page.set_content(document, timeout=10_000)
            sys.stdout.buffer.write(page.pdf(prefer_css_page_size=True, print_background=True))
        finally:
            browser.close()


if __name__ == "__main__":
    main()
