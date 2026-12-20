# Upgrade Phase 2 — Independent API and contract checks

**Status: complete for the approved Phase 2 scope.** Upgrade Phase 3 is pending.

See the [approved upgrade plan](../docs/agent-upgrade-plan.md), [scope decision](evaluation-scope-decision.md), and [Phase 1 readiness record](upgrade-phase-1-progress.md). This work applies to reviewed generic workflows. Legacy task-adapter verification remains a separate regression path. Verification used the existing Windows virtual environment, local Chromium and PostgreSQL. The working-tree baseline was `main` at `80c0528` with earlier upgrade changes present.

## Implementation

| Requirement | Implementation and evidence contract |
| --- | --- |
| Continue eligible required GETs | The [workflow](../qa_poc/browser_workflow.py) preserves browser and provider stops while handing eligible checks to the deterministic [verifier](../qa_poc/deep_verification.py). Check dependencies still apply. Browser startup/navigation failure, provider rejection, and exhausted model budget can leave enough budget for GETs. The recovery path skips unactioned browser work, DB and replay. |
| Named-session checks | The verifier traces reviewed dependencies to `needs_login` checks in the requested session. It blocks the GET unless the prerequisites passed, and forwards cookies only from that session. Browser-authenticated schema reads use the same context. The added tests inspect actual request cookies on the controlled server. |
| Request limits | Document fetches, required reads, optional reads, and read-only replay within verification share the run deadline and available action budget. Guards check cancellation and time immediately before a new request and during body collection. Requests use the lesser of the remaining wall budget and the existing four-second transport timeout. Request counts appear under `budgets_used.api_requests`. Configured owned-record cleanup keeps its existing separate lifecycle. |
| Documented responses | An [opt-in contract](../qa_poc/deep_contracts.py) checks an exact OpenAPI 3.0/3.1 status entry, a reviewed JSON media type or documented empty body, and [bounded schema structure](../qa_poc/api_contract.py). Included schema features are local component references, primitive types, objects, required keys, array items, and boolean additional properties. Evidence records observed status, media type and body state plus a value-free shape for the reviewed schema. Explicit legacy JSON-value checks still save the configured extracted value under existing redaction. |
| Evidence classification | Documented status/media/shape mismatches and malformed or missing JSON bodies produce assertion failures. Valid empty bodies pass an empty contract. Transport errors, timeouts, missing documentation, unsupported schema features and evidence limits are inconclusive. Missing authentication prerequisites or missing named sessions block before contacting the endpoint. |
| Bounded specialist choices | Required reads execute before optional ones. After a required API discrepancy, one approved option is executed directly. Where several are approved, the live operator can choose one using only reviewed IDs, purposes and the discrepancy code. The trace records offered, requested and selected IDs, provider tool-call ID where present, and evidence references. No optional response verdict changes the required objective. Scripted modes make no model call for multi-option groups. |
| Offline scoring and dashboard | The [scorer](../qa_poc/experiments.py) recomputes contract verdicts from recorded observations and the approved check. It retains legacy status/field scores and now handles legacy status-only evidence. The [dashboard settings guide](../docs/dashboard.md) covers the new contract field and reviewed optional reads. |

## Verification

The [focused suite](../tests/test_upgrade_api.py) uses real Chromium where needed and real requests against controlled loopback HTTP applications. Model-selection and quota failures use test doubles. The contract fixture supplies a catalog object through a local schema reference, a dispatch array with a vendor JSON media type, and a documented empty response. It also distinguishes wrong status and media type, truncated JSON, valid JSON null, missing keys, boolean in an integer field, absent JSON data, a closed connection, and unsupported schema features. Offline scoring recomputes the wrong-type result even after the saved verdict label is replaced.

The first focused invocation had one passing test and 11 failures caused by a missing test import. Correcting the harness produced **12 passed** in `.local/upgrade-phase2-focused`. That attempt predates the expanded negative cases and saved-evidence refinements. Final-code verification is recorded below.

The initial full suite produced **128 passed, 2 failed** in `.local/upgrade-phase2-regression`. Both failures were exact legacy report compatibility checks. The browser-only dashboard expected status-only `actual` to contain only status. The generic bundled task revocation workflow expected status and the configured value. Actual HTTP and session assertions passed in both runs. The implementation restored the historical payloads and kept the richer fields on opt-in contracts and unavailable evidence. The historical cursor-preview test passed in this attempt.

The final-code focused invocation produced **13 passed** in `.local/upgrade-phase2-focused-final`.

The final full suite produced **131 passed** in `.local/upgrade-phase2-regression-final`, including browser-only dashboard compatibility, authenticated/full-stack dashboard verification, all five generic bundled-task candidates, the legacy three-build comparison, Phase 0/1 tests, and offline scoring. The cursor-preview regressions passed on this run. The earlier intermittent screenshot-pointer failure remains recorded in Phase 0. The suite reported 17 dependency deprecation warnings.

The scorer regression also passed separately in `.local/upgrade-phase2-scorer-copy` after the test harness was updated to tamper with a disposable copy and preserve the original run evidence. The verifier and scorer code were unchanged after the full regression.

| Run | Evidence verified |
| --- | --- |
| `run_b4c2aabb3f1a` | Catalog object, dispatch array and empty response passed. Seven deliberately incompatible responses failed. Unsupported schema and transport loss remained inconclusive. |
| `run_5e393dddf351`, `run_d89852d3c036`, `run_d821841856fa` | Browser startup, navigation and simulated provider quota stops each allowed one independent GET and zero browser-dependent GETs. |
| `run_3fc42fd2655b`, `run_5e3f07c58188` | Successful named login sent one protected GET with the exact fixture cookie. Failed login sent none, even though the fixture issued a cookie. Wrong-session and unapproved auth dependencies sent none. |
| `run_71e67a251abc`, `run_ca01cec19111`, `run_34670d2c77c5` | Cancellation, deadline exhaustion and action exhaustion each preserved the first result and prevented the next GET. |
| `run_ee463a17c70c`, `run_14d555cbd006`, `run_2b44dd408e53` | The forced read needed no API model decision. A provider double selected an approved read from two options. An out-of-scope choice produced no optional request. |

### Commands

```powershell
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_api.py --tb=short --basetemp .local/upgrade-phase2-focused-final
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests --tb=short --basetemp .local/upgrade-phase2-regression-final
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_api.py::test_real_http_contracts_and_offline_rescoring --tb=short --basetemp .local/upgrade-phase2-scorer-copy
node --check qa_poc/dashboard_assets/app.js
git diff --check
```

## Limitations and next phase

- Schema composition, arbitrary constraints, external and recursive references, non-JSON response schema validation and broad endpoint discovery are outside the supported subset. Optional probes provide status and media-type evidence only.
- A synchronous request already in progress stops at a transport checkpoint. Cancellation and deadlines prevent further requests. The existing cleanup path may still reconcile an authorized run-owned resource after an execution stop.
- Continuation uses already-satisfied prerequisites. A check that depends on ownership discovery needs established ownership evidence. The existing cleanup reconciliation remains responsible for resources that might have been created before a browser stop.
- Optional model choice and simulated Groq quota handling use provider doubles. Hosted provider behavior was outside this verification. The quota fixture uses zero retries. The [historical cursor-preview failure](upgrade-phase-0-progress.md) remains part of the regression history.
- Upgrade Phase 3 owns testing rejection of the exact pre-logout server session and adding read-only database row cardinality. The older Studio run still has unverified server-session revocation and unresolved application-data disposition. No final campaign was launched.
