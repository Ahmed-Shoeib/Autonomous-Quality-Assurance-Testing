"""Render a QA summary and source snippets for findings with a code location."""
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
header { border-bottom: 3px solid #127a61; padding-bottom: 16px; margin-bottom: 22px; }
h1 { margin: 0 0 7px; font-size: 25pt; }
h2 { font-size: 14pt; margin: 26px 0 8px; break-after: avoid; }
p { margin: 6px 0; overflow-wrap: anywhere; }
.reference, .coverage { color: #526773; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th, td { text-align: left; padding: 9px 10px; overflow-wrap: anywhere; border-bottom: 1px solid #dfe9e5; }
th { background: #eaf5ef; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
.summary td { font-size: 18pt; font-weight: 650; }
.source-code h2 { margin-top: 14px; }
.source-finding h3 { font-size: 11pt; margin: 8px 0 4px; break-after: avoid; }
.source-finding p { margin: 4px 0; }
.source-path { break-after: avoid; }
.source-finding pre {
    font-size: 9pt; white-space: pre-wrap; overflow-wrap: anywhere;
    tab-size: 4; background: #f3f6f5; padding: 6px 8px; margin: 4px 0;
}
"""


def source_code_section(findings):
    entries = []
    for finding in findings:
        diagnosis = finding.get("diagnosis") or {}
        source = diagnosis.get("source") or {}
        file = source.get("file")
        lines = source.get("lines")
        if not file or not lines:
            continue
        status = diagnosis.get("root_cause_status") or finding.get("root_cause_status")
        label = "Verified" if status in ("VERIFIED", "CONFIRMED") else "Suspected"
        snippet = "\n".join(f"{row['line']} | {row['text']}" for row in lines)
        explanation = diagnosis.get("explanation")
        uncertainty = diagnosis.get("uncertainty")
        details = ""
        if label == "Suspected":
            detail_text = " ".join(text for text in (explanation, uncertainty) if text)
            if detail_text:
                details = f"<p>{escape(detail_text)}</p>"
        entries.append(
            f'<article class="source-finding"><h3>{escape(finding.get("rule_id", ""))} ({label})</h3>'
            f'<p class="source-path"><code>{escape(file)}</code></p>'
            f"<pre><code>{escape(snippet)}</code></pre>{details}</article>"
        )
    return '<section class="source-code"><h2>Source Code</h2>' + "".join(entries) + "</section>" if entries else ""


def report_document(run_id, project_name, report):
    checks = report.get("assertions", [])
    counts = Counter(check.get("outcome") for check in checks)
    outcomes = ("PASS", "FAIL", "BLOCKED", "INCONCLUSIVE")
    headings = "".join(f"<th>{outcome.title()}</th>" for outcome in outcomes)
    totals = "".join(f"<td>{counts[outcome]}</td>" for outcome in outcomes)

    def cells(*values):
        return "<tr>" + "".join(f"<td>{escape(str(value))}</td>" for value in values) + "</tr>"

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
    bug_candidates = report.get("bug_candidates", [])
    findings = "".join(cells(finding.get("rule_id", ""), finding.get("behavioral_status", "Observed"),
                             finding.get("root_cause_status", "Unconfirmed")) for finding in bug_candidates)
    finding_section = (
        f"<h2>Findings</h2><table><thead><tr><th>Check</th><th>Behavior</th><th>Cause</th></tr></thead>"
        f"<tbody>{findings}</tbody></table>" if findings else ""
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>QA report {escape(run_id)}</title><style>{STYLES}</style>
<header><h1>QA test report</h1><p>{escape(project_name)}</p><p class="reference">Run {escape(run_id)}</p></header>
<table class="summary"><thead><tr>{headings}</tr></thead><tbody><tr>{totals}</tr></tbody></table>
<p class="coverage">Results reflect the checks configured for this run.</p>
<h2>Test results</h2>
<table><thead><tr><th>Check</th><th>Layer</th><th>Outcome</th></tr></thead><tbody>{check_rows}</tbody></table>
{finding_section}
<h2>Cleanup</h2><table><tbody>{cleanup_rows}</tbody></table>{source_code_section(bug_candidates)}</html>"""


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
