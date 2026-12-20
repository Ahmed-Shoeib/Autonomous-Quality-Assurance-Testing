# Upgrade Phase 3 — Authentication and database verification

Read the [approved upgrade plan](../docs/agent-upgrade-plan.md) and [Phase 2 progress](upgrade-phase-2-progress.md). Phase 3 adds declarative PostgreSQL cardinality and an exact session-store audit for compatible deployments. The original requirement for post-logout endpoint rejection remains open.

The [follow-up release run](evaluation-release-progress.md) verified that the current signed-out browser received HTTP 401 after normal logout, alongside exact prior record deletion and unrelated-session retention. Direct rejection using the prior credential remains a distinct unverified requirement.

| Acceptance item | Implementation and evidence |
| --- | --- |
| Zero, one, and multiple matching rows | [Database checks](../qa_poc/deep_contracts.py) support a literal key, the existing ownership-verified key, or a tracked run marker. The [verifier](../qa_poc/deep_verification.py) selects a constant with `LIMIT 2`, a bound parameter, validated identifiers, a read-only connection and a bounded statement. Saved-value checks retain their existing single-row semantics. |
| Exact pre-logout identity | The audit requires a reviewed, passed login before its dependent logout in the same named session. It checks that the cookie's deployed lookup key identifies exactly one row before logout, then checks the same key after logout. The browser credential and lookup key are excluded from artifacts. No request is authenticated with the prior credential after logout. |
| Server-side result versus browser state | An evidence-backed row removal and browser credential removal are separate report fields. Missing preconditions or unavailable evidence are blocked or inconclusive. The bundled task server checks this table for session validity. The observed result confirms store deletion for this deployment. A direct post-logout endpoint rejection was not measured. |
| Negative case | The [offline regression](../tests/test_upgrade_session_store.py) supplies synthetic evidence for a removed browser credential with the server row still present. The scorer classifies that case as a failure. No deliberately defective logout deployment was exercised and no prior credential was reused. The original end-to-end negative case remains open. |
| Cross-layer ownership and cleanup | The task and booking development fixtures check the run-owned saved value and one matching row, and preserve their original API, ownership, reload where applicable, cleanup, and sentinel checks. The normal logout case is an extra development regression and leaves the campaign matrix untouched. |

The [dashboard guide](../docs/dashboard.md) documents configuration. The session audit currently supports cookie-based deployments with a SHA-256 lookup column and a row-deletion revocation contract. Stateless sessions, session providers without this reviewed store, and revocation represented only by an update are unsupported. Studio's historical server-session revocation remains unverified and its application-data disposition unresolved. The normal Task Lab logout audit submits authentication requests and does not establish that a business record exists.

## Attempts

- Initial task and booking run in `.local/upgrade-phase3-fullstack` had one pass and one failure. The booking check passed, as did the Task Lab cross-layer case. The task ownership case `run_cefbe3358069` stopped after an uncertain submit and did not replay it. The next task regression passed that case. The intermittent attempt remains recorded.
- First focused run in `.local/upgrade-phase3-focused` had three passes and one failure. The new cardinality test used the library heading as its expected document title. The cardinality results themselves matched the test expectations. The title fixture was corrected.
- Task Lab logout `run_15097305db8d` showed a one-to-zero session-store transition and unchanged unrelated session rows. Review of its persisted artifact found that the report redactor replaced the non-secret browser removal boolean. The evidence field was renamed and a regression now compares persisted evidence with the in-memory result.
- Final focused cardinality and session-store tests passed **3 tests**. Run `run_703ab28ae4b9` observed zero, one, and multiple rows as configured, and an intentionally wrong cardinality expectation failed and was independently rescored.
- Final Task Lab and booking integration passed **2 tests**, including all five earlier generic Task Lab candidates. Task Lab cross-layer count `run_b62ad5cb4bcc`, clean logout `run_d795f2a4ad55` and booking count `run_2d0eb7683505` passed. The logout run verified persisted browser-removal evidence and preserved unrelated session rows. Both business workflows verified scoped cleanup and sentinel survival.
- The full regression run passed **134 tests**, including the three-build comparison and the cursor-preview checks, with 17 dependency deprecation warnings. It started before the evidence-field rename. The two final focused invocations above tested the updated verifier, persisted evidence and scorer. The [earlier intermittent cursor-preview failure](upgrade-phase-0-progress.md) remains recorded.
- Verification uses deterministic browser scripts, Chromium, local HTTP deployments, and local PostgreSQL. The negative session case uses synthetic scorer evidence. No hosted provider or final campaign was invoked.

## Reproduce

```powershell
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_session_store.py --tb=short --basetemp .local/upgrade-phase3-count-final
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_phase_e_tasks.py tests/test_phase_e_targets.py::test_booking_browser_api_postgres_and_scoped_cleanup --tb=short --basetemp .local/upgrade-phase3-fullstack-final
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests --tb=short --basetemp .local/upgrade-phase3-regression
git diff --check
```
