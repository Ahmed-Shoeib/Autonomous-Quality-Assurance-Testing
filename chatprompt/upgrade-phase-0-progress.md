# Upgrade Phase 0 progress

## Baseline

- Branch `main`, upstream `origin/main`. Baseline revision `80c052806e44385c0eed80683bbb602c5345cc65`.
- Initial working tree had one untracked file, `docs/agent-upgrade-plan.md`, containing the earlier draft. It was preserved as `docs/agent-upgrade-plan-draft.md`. There were no initial tracked modifications.
- The reviewed replacement is [QA Testing Agent upgrade and evaluation plan](../docs/agent-upgrade-plan.md). See [Evaluation scope decision](evaluation-scope-decision.md) for the 360 controlled slots, 45 public slots and reuse of 48 campaign observations in the generic comparison.
- No final evaluation or live provider run is authorized in this phase.

## Reproduce the Phase 0 checks

From a Windows PowerShell in the repository root with the installed virtual environment, workspace Chromium and the existing disposable PostgreSQL test configuration:

```powershell
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_phase_a.py tests/test_phase_c.py tests/test_phase_d.py tests/test_dashboard.py tests/test_dashboard_browser.py tests/test_experiments.py tests/test_evaluation_freeze.py tests/test_telegram.py --tb=short --basetemp .local/upgrade-phase0-baseline
```

The baseline command completed with **51 passed**. The tests use controlled fixtures, provider doubles or deterministic runners. Keep baseline and post-change artifacts in different ignored directories. The previous non-integration planning check recorded 16 passed and 4 skipped.

## Shared-file ownership for later phases

| Owner | Primary ownership and review boundary |
| --- | --- |
| Member 1, UI | Browser observations, readiness predicates, browser actions, and fixture behavior. Propose changes to browser plan types through Member 5. |
| Member 2, API | Read-only HTTP and schema evaluation. Own the API section of the verification contract and review scheduler dependencies with Member 5. |
| Member 3, Auth/DB | Session-bound verification and read-only PostgreSQL. Own the auth/DB portion of the verification contract. Coordinate edits to `deep_contracts.py` and `deep_verification.py` with Member 2. |
| Member 4, Diagnosis | Issue-code semantics, report projection, dashboard and PDF diagnosis presentation. Review evidence shape and redaction with each producer. |
| Member 5, Integration/Evaluation | Shared `contracts.py`, `schemas.py`, generic orchestrator and final merge. Own evaluation manifests, parity, private scoring and release checks. Require review from the affected owner for changes to a shared contract. |

## Implementation and verification

### Interfaces for the next phases

- `ReviewedWorkflow.requirements` is optional. Each mapped entry has a stable `id`, a zero-based `outcome_index` in `request.objective.expected_outcomes`, and either `check_ids` or `unsupported_reason`. Every expected outcome must appear exactly once. `compile_reviewed_plan` validates references to the combined browser and verification catalog before approval or execution. The existing scheduler still requires dependencies to refer to earlier checks. The optional field is omitted when a legacy plan is serialized.
- `report.json` adds `execution_status`, `objective_outcome`, `requirement_coverage`, ordered `issues`, `first_failure` and `stopping_issue`. `stop_reason` and the existing assertion/finding keys remain available. Legacy plans have `requirement_coverage.status = "unmapped"` and `objective_outcome = "UNMAPPED"`. Mapped results require registered, saved evidence for conclusive checks. Aggregate priority is failure, blocked, inconclusive, untested, then pass. Evidence strength and public-facing projections can be extended later without replacing the report format.
- `RunIssue` carries category, stage, code, optional check ID and evidence references. The runner records setup/execution interruption, cancellation, provider rejection, first assertion mismatch, and persistence/cleanup issues at their existing boundaries. Detailed attribution and dashboard/PDF presentation remain Phase 4.
- `specialist_decisions.jsonl` records validated role, check/action IDs, source, allowed operations, requested/selected operation, evidence references and model tool-call linkage. Generic browser choices and existing deterministic browser/API/DB checks write this trace. It contains no raw model prompt, credential, or session state. Existing event and model artifacts remain available. No new model-driven specialist choices were added in Phase 0.

### Verification

The first focused run exercised the contracts and exposed a test expectation that disagreed with the stated precedence. Cancellation before a dependent check yields cancelled execution and a blocked objective because the dependency could not pass. The test was corrected to verify both fields and the cancellation issue without changing the precedence.

The first integration-enabled post-change attempt finished with 73 passed and one failure. The dashboard's Chromium fixture finished its check, wrote the mapped objective result and logged the model and API decisions. Its final screenshot frame lacked the expected pointer metadata. The existing preview is best effort. The original run evidence remains in `.local/upgrade-phase0-postchange`. Verification was repeated without changing the preview implementation.

```powershell
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_phase_a.py tests/test_phase_c.py tests/test_phase_d.py tests/test_dashboard.py tests/test_dashboard_browser.py tests/test_experiments.py tests/test_evaluation_freeze.py tests/test_telegram.py tests/test_upgrade_contracts.py tests/test_rate_limits.py --tb=short --basetemp .local/upgrade-phase0-verified
```

The separately repeated contract and provider tests returned **24 passed**. They cover malformed mappings and dependencies, cross-layer resolution, validation before provider construction, legacy serialization, all aggregate outcome cases, terminal issues, and trace redaction.

The full post-change suite rerun returned **75 passed**. The real dashboard worker used Chromium and a local model-provider double. Its report showed finished execution and a failing mapped objective for the configured HTTP mismatch. It emitted linked model browser choices and separate deterministic API decisions. The preview cursor assertion also passed on rerun. Generic legacy browser runs reported unmapped coverage. PostgreSQL, older report access, PDF export, mocked Telegram delivery and the historical evaluation seal passed their regression checks. JavaScript syntax was unchanged by Phase 0. Git whitespace checks and cohort ID/arithmetic checks passed. No live provider or production delivery was verified.

## Carry forward

- Phase 1 starts with improved browser readiness; preserve the known async inventory history and add a structurally different fixture. Add richer per-step failure evidence on top of the Phase 0 contracts.
- Phase 2 owns independent API scheduling and contract validation. Phase 3 owns logout and row cardinality. Phase 4 owns diagnosis presentation, complete scorer integration and release comparisons.
- The current benchmark matrix and runnable seal still use the historical policy. Do not generate or launch a revised campaign using that seal. Keep the 360 controlled, 45 public, and 48 additional same-tool runs in their agreed ledgers when the versioned policy lands.
- The Phase 0 working tree includes the saved replacement and archive, the new decision/progress documents, updated handoff pointers and regression tests. Local baseline and post-change artifacts are ignored. The new documents and tests are necessary project files and should be transferred with the code. No Phase 0 commit or push was requested.
