# QA Testing Agent upgrade plan

Planning baseline is commit `80c0528`. This plan covers the four upgrades discussed for the existing QA agents and assigns integration and evaluation to a fifth owner. Estimates are for implementation and local verification by people familiar with the repository. They exclude provider delays and time spent waiting for independently prepared evaluation inputs.

The linked **Plan Parallel Compression** conversation covers a separate gzip and gRPC project. Its plan is a useful format reference for defining compatibility, task ownership, evidence, and controlled comparisons. The QA upgrades use the existing scheduler and reviewed workflows.

## Architecture and compatibility

- Preserve the generic browser entry points in QA Studio and the CLI, the bundled Task Lab adapter, the three comparison modes, and the same-tool single-operator comparison. Existing saved plans and profiles retain their behavior unless an operator enables a new check.
- Keep browser actions model-selected in live mode and evaluate readiness, dependencies, HTTP/JSON results, and database results deterministically. Keep execution sequential across steps that share a browser session or test data.
- Add structured reasons to assertion and run evidence while retaining existing verdicts and report keys. Keep the dashboard, CLI exit codes, offline scorer, client PDF, and Telegram delivery compatible. Client PDFs should use a short, redacted summary.
- Keep app-specific paths, expectations, identities, and data mappings in reviewed settings or test jobs. Support forms such as profile settings and reservations through their existing controls, with browser-visible persistence as the fallback when no verifier connection exists. Keep real secrets and evaluator labels outside plan inputs and evidence.
- Keep API checks scoped to configured read-only endpoints and database access to approved read-only PostgreSQL operations. Follow existing safeguards for cancellation, deadlines, approved submissions, and run-owned cleanup. Any changes to accepted inputs or scorer behavior require a rebuilt candidate and renewed verification before evaluation.

## Work packages

| ID and owner | Priority and effort | Deliverable | Dependencies and main files |
| --- | --- | --- | --- |
| **U1 · Member 1 · UI Explorer** | P0, 2–3 person-days, medium uncertainty | Extend existing readiness conditions to describe loading finished, a named control becoming enabled, or visible result data stabilizing. Capture the last observation and reason when a gate expires. Provide reviewable settings for the new conditions. | Agree on reason codes with U4. Use `qa_poc/workflow_contracts.py`, `browser_actions.py`, `browser_workflow.py`, and `evaluators.py`. |
| **U2 · Member 2 · API Explorer** | P0 for scheduling, P1 for schema checks, 2–4 person-days, medium-high uncertainty | First, let independent configured GET checks finish when browser navigation or the model stops recoverably. Require a passed prerequisite and the named session for authenticated checks. Second, add opt-in response conformance for a defined OpenAPI subset covering required properties, JSON types, and array items. | Agree on typed interruptions with U4. Use `qa_poc/browser_workflow.py`, `deep_contracts.py`, `deep_verification.py`, and `dashboard_assets/app.js`. |
| **U3 · Member 3 · Auth & Database** | P1, 3–5 person-days, high uncertainty | Add a reviewed logout check against an ordinary authenticated endpoint. Add a declarative cardinality check for zero, one, or multiple matching rows while keeping the existing single-row value check. Keep server-session revocation, closing the browser, and business-record removal separately reported. | U2 provides session and dependency handling. Use `qa_poc/deep_contracts.py`, `deep_verification.py`, `browser_workflow.py`, and the full-stack fixture tests. |
| **U4 · Member 4 · Diagnosis** | P0 for contracts, P1 for presentation, 2–3 person-days, medium uncertainty | Record the first supported cause category, operation, evidence references, and replay disposition. Show actionable details in the dashboard and concise categories in the client PDF. Preserve the distinction between a reproduced mismatch and a likely source hint. | Define the record shape before U1–U3 implementation. Use `qa_poc/schemas.py`, `runner.py`, `reporting.py`, `replay.py`, `report_pdf.py`, and dashboard assets. |
| **U5 · Member 5 · Evaluation and integration** | P0 throughout, 2–4 person-days, high uncertainty for live measurements | Capture the baseline, maintain paired fixtures and expected outcomes, integrate the work packages, and publish before/after results. Own regression and release gates. | Start immediately. Requires U1–U4 for final comparison. Use `tests/test_phase_c.py`, `tests/test_phase_d.py`, `tests/test_dashboard_browser.py`, `tests/test_experiments.py`, and the Phase E progress and evidence pack. |

Estimated total is **11–19 person-days**, with parallel work after the interface review. Calendar duration depends on team availability and provider access.

### U1 · Readiness before judging

The async inventory miss already led to a reviewed readiness gate that is separate from the expected passing value. A later live run detected that seeded defect. Preserve both historical results and extend the existing gate to additional signals, such as a reviewed busy-to-ready transition or a named control becoming enabled. The same gate must work for clean and changed results. Use the existing deadline and capture last observed state, elapsed wait and the reason it stopped.

**Acceptance.** On the same reviewed objective, the delayed clean response passes and the delayed wrong terminal response fails with captured evidence. A page that never becomes ready is inconclusive, with its unmet condition recorded. Verify on both the async inventory fixture and a structurally different form or settings page. A transient or stale observation must leave the run free to reobserve without repeating an uncertain submission.

### U2 · API checks continue when their prerequisites allow

The reviewed generic runner currently runs deeper checks after browser execution returns. A browser or model exception can prevent that phase from running. Route recoverable failures into a result the API phase can consume. Continue only eligible read-only checks within the remaining run budget. An explicit stop or exhausted deadline still stops new work. Require a passed login dependency and the active named session before reading a session-bound endpoint. Preserve already collected browser results and finish cleanup through the existing lifecycle.

For conformance, reuse the optional OpenAPI path that currently verifies the declared GET operation exists. Validate against the configured response schema and document supported constructs. Resolve supported references within the reviewed document. Report an unavailable schema or unsupported construct as insufficient evidence. Record a precise field path when a supported schema finds a mismatch.

**Acceptance.** Force a controlled browser startup failure and a simulated provider rejection in separate cases. An independent public GET still executes, a login-dependent GET remains blocked with its reason, and cancellation sends no additional request. Across two unrelated response shapes, verify a valid response, a missing required field, and a wrong JSON type. A schema failure includes the field path and expected versus observed type. Verify evidence links and counts in the API Explorer card.

### U3 · Session revocation and stored data

For logout, configure the approved UI action, named account, and a same-site endpoint that normally requires an authenticated session. On the controlled fixture, establish that the current test session can access the endpoint, perform normal logout, then check whether that same test session is rejected. Record only the resulting status and assertion. Keep session material inside the authorized runtime. Browser closure alone is never verification of server-side revocation.

For saved data, retain the existing exact-one-row value check. Add a cardinality check that reports zero, one, or multiple results for an approved key or run ownership marker. A bounded query can distinguish these outcomes without fetching whole rows. Keep parameters bound, identifiers validated, statements short, and the verifier transaction read-only. Cover two unrelated mappings, such as Task Lab records and booking records.

**Acceptance.** A valid logout produces the expected transition in access. Missing pre-logout authorization or missing session evidence produces a blocked or inconclusive result. For the DB check, verify zero, one, and multiple matching records under distinct fixture conditions and exercise one saved-value check. Scoped cleanup must preserve an unrelated sentinel. Browser-only runs still start with only a URL, a reviewed objective, and any browser credentials their workflow needs.

### U4 · Diagnosis and client reporting

Add a small structured failure record with an operation or check ID, category, concise explanation, and evidence references. Keep the assertion outcome separate. Use categories for **application mismatch**, **agent execution**, **provider**, and **insufficient evidence**. Represent cancelled runs explicitly. A functional mismatch may be reported when a reviewed assertion was evaluated against usable evidence. Reserve reproduced behavior for a successful replay or independent confirmation. A reviewed source hint with a matching version can identify a likely location.

**Acceptance.** A known mismatched UI result, a browser timeout, a provider rejection and missing evidence receive different categories. Unknown provider outcomes or blocked prerequisites never become application findings. The dashboard shows expected versus observed values and replay status. The PDF shows a client-safe explanation, verdict and cleanup status. Opening an older report, downloading its PDF, and handling a completed run with Telegram disabled still work.

## Integration order

1. **Baseline and contracts.** Member 5 records the starting commit, runs the relevant existing checks, and freezes paired development cases. Agree on the readiness, dependency, run status and failure-reason contracts before modifying the shared runner. Identify who owns edits to each shared file.
2. **Two small vertical changes.** Land U1's readiness evidence and U2's independent scheduling with focused regressions. Integrate each separately so changes in misses or blocked outcomes can be attributed. Confirm browser-only and bundled Task Lab behavior after each merge.
3. **Cross-layer coverage.** Merge U2 response conformance and U3 after the dependency handling is stable. Run the Task Lab and synthetic booking cases with the same approved inputs and fixture resets. Finish U4's dashboard and PDF presentation against real reports.
4. **Final regression and measurement.** Run the selected test suite, bundled three-build comparison, and one browser-only and one full-stack dashboard run. Confirm that independent checks can continue after recoverable failures within budget, and that cancellation stops new checks while cleanup and reporting still finish. Rebuild and identify the evaluation candidate before any final measurements.

## Measurement and release gates

- Measure clean pass rate, detected seeded failures, false positives, blocked and inconclusive rate, and median runtime. Report model tokens, retries, and provider blocks for live attempts. Compare the same objective, resets, budgets, model settings, and scoring rules before and after. Preserve blocked attempts and historical results.
- Run deterministic comparisons before live comparisons. Use at least three matched repetitions on selected development cases and show the per-case outcomes as well as totals. Keep provider behavior and deterministic evidence evaluation visible in the results. These development runs do not satisfy the final campaign.
- Use `QA_INTEGRATION=1` for the targeted Chromium and PostgreSQL test suite where supported. Verify `tests/test_phase_c.py`, `tests/test_phase_d.py`, `tests/test_dashboard_browser.py`, `tests/test_experiments.py`, and `tests/test_telegram.py` during integration. Record exact commands, results, and environment limitations.
- Keep the independently held portal implementation and evaluator labels inaccessible to the runner. Preserve the existing five-target, 25-objective benchmark and both full-stack targets. Final measurement still depends on independent contributor and evaluator inputs, deployment isolation, and a verified candidate freeze. Keep this plan and its development measurements distinct from the sealed evaluation.
- Defer broad endpoint discovery, generic API writes, arbitrary database queries, additional agents, and a new distributed scheduler. Approved actions, same-site configuration, and evidence-based assessments are sufficient to test these upgrades.
