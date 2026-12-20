# Upgrade Phase 4 — Diagnosis and reporting

**Status: Phase 4 implementation and local regression complete.** See the [approved plan](../docs/agent-upgrade-plan.md) and [Phase 3 record](upgrade-phase-3-progress.md). Evaluation packaging, external signoff, and final measurement remain open.

The subsequent [release verification](evaluation-release-progress.md) verified genuine hosted Groq diagnosis selection and the ensuing deterministic replays. The earlier local regressions below retain their original verification context.

| Requirement | Implementation |
| --- | --- |
| Useful diagnosis decision | [Deep verification](../qa_poc/deep_verification.py) supports opt-in `prioritize_replay` with approved `replay_failures`. The live [model path](../qa_poc/browser_workflow.py) can rank the first follow-up among multiple eligible checks, with at most 12 candidate IDs and three replays. A single eligible check runs deterministically. An invalid or unavailable selection falls back to reviewed order. Traces distinguish model requests, accepted choices, fallback, and deterministic replay evidence. The model sees reviewed check IDs, layer names, and whether a reviewed hint exists. |
| Bounded evidence | [Browser replay](../qa_poc/replay.py) keeps the fresh-context, read-only scope. Authentication- or submission-dependent replay, named-session API reads, and logout session-store snapshots are excluded from prioritized replay. Cancellation and deadline signals propagate out of replay. Optional diagnosis never changes an assertion verdict. |
| Separate causes and outcomes | [Report assembly](../qa_poc/reporting.py) retains the first failure, final stop, and contributing issues. The deep verifier adds configuration or environment issues for transport/capability failures and insufficient-evidence issues for unsupported or unavailable evidence. Browser no-progress has an agent-execution code. Required result coverage remains independent of execution status. Missing saved assertion evidence is explicit. |
| Evidence levels | Existing behavior and cause fields are retained. Findings additionally expose the strongest backed level, replay outcome, and independent cause status. Matched source hints identify a likely location. The runner has no independent causal verification step. |
| Dashboard and client PDF | The [report dialog](../qa_poc/dashboard_assets/app.js) shows requirement-to-check links, first and final issues, the timeline, replay outcomes, and local artifacts. The [PDF summary](../qa_poc/report_pdf.py) uses status/count/identifier summaries and omits raw values, free-form stop reasons, source excerpts, and artifact paths. Existing PDF downloads and Telegram delivery retain their documented interfaces. |

## Verification

- The first focused attempt in `.local/upgrade-phase4-focused` recorded **53 passed, 1 failed**. The dashboard assertion expected title case for an uppercase status token. The case-sensitive fixture assertion was corrected.
- The [diagnosis tests](../tests/test_upgrade_diagnosis.py) cover choosing between two eligible replays, falling back after an unapproved selection, skipping a model call for a single candidate, rendering coverage and evidence in Chromium, and generating a client PDF with only approved summary fields. Model responses use doubles. No hosted provider measurements were performed.
- Final focused diagnosis suite passed **5 tests**. Replay runs `run_5c9b74351007`, `run_221306427b6d`, and `run_3814bc094f1d` recorded the specialist choice paths and evidence levels. A separate final PDF, dashboard-download and Telegram regression passed **5 tests**. The representative final PDF rendered on one A4 page and was visually inspected from a Poppler raster preview.
- The broad regression passed **139 tests** in `.local/upgrade-phase4-regression` with 17 dependency deprecation warnings. It included the generic, full-stack, and three-build workflows, source diagnosis checks, scorer, legacy cursor-preview checks, and report delivery. The PDF spacing adjustment was verified by the separate focused invocation. Historical failures remain recorded.

## Reproduce

```powershell
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_diagnosis.py --tb=short --basetemp .local/upgrade-phase4-diagnosis-final
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests --tb=short --basetemp .local/upgrade-phase4-regression
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_diagnosis.py::test_dashboard_report_renders_coverage_and_actionable_evidence tests/test_dashboard.py::test_client_report_pdf_is_downloadable_only_from_local_session tests/test_telegram.py --tb=short --basetemp .local/upgrade-phase4-pdf-final
node --check qa_poc/dashboard_assets/app.js
git diff --check
```

## Carry forward

- Phase 3 verified read-only cardinality and exact session-store row deletion. Direct endpoint rejection of the pre-logout credential and an end-to-end defective logout deployment were not verified. Studio's historical server-session revocation and application-data status remain open.
- Source hints and replay remain distinct from independently verified causes. The live follow-up demonstrates hosted replay prioritization for two eligible reads in a controlled fixture.
- The historical intermittent cursor-preview failure and provider reliability limits remain in the earlier records. Final before/after comparisons, the revised seal, evaluator isolation checks, final measurement, second-laptop reproduction, and academic evidence updates remain release gates.
