# Upgrade Phase 1 progress

**Phase 1 complete.** Phase 2 and the final benchmark remain on hold.

## Implementation

- **Reviewed readiness.** `WorkflowStep.readiness` accepts a bounded set of conjunctive conditions. They cover document/visible `aria-busy` completion, one exact named enabled control, and a quiet interval for a visible status, visible text, or complete semantic table projection. The wait starts on entry for a check-only step, or immediately after its reviewed action and optional named control succeed. The runtime observes during the wait without model calls or repeated actions. When settled, it compares the final observation against the separate assertion. The old `gate` and `wait` formats remain supported for existing plans.
- **Semantic rows.** `WorkflowStep.table` selects a visible native HTML table by caption or accessible name, or requires a unique visible table. It projects up to eight reviewed headers and 30 visible rows, with cells bounded to 160 characters. It preserves displayed row order and skips hidden rows. Incomplete, ambiguous, unsupported, or overflowing projections cannot satisfy a table assertion. Exact row lists and structured readiness are usable through the existing plan JSON editor and approval path.
- **Evidence and recovery.** Wait evidence captures a trigger, bounded sample timeline, final observation, unmet conditions, and elapsed milliseconds. Typed issues distinguish timeout, interrupted observation, missing trigger, and incomplete table evidence. The offline browser scorer rechecks the readiness proof and matches action-triggered readiness to a successful recorded tool event. Fresh-context replay can re-evaluate structured readiness on read-only workflows. The existing mutation replay guard remains active. Network retry, submission authorization, and the preview implementation retain their existing behavior. A settled readiness check requests a normal preview after evaluating the assertion.

Key code is in `workflow_contracts.py`, `browser_actions.py`, `readiness.py`, `browser_workflow.py`, `replay.py` and the browser evidence branch of `experiments.py`. See the [reviewed JSON examples](../docs/dashboard.md#review-dynamic-browser-steps).

## Verification

The first targeted pass ran **28 tests successfully** using the Phase 0 contracts and the new readiness scenarios. The inventory fixture checked delayed correct and incorrect stock status and a loader that never settled. The settings fixture used a real local form POST followed by a changing result table, with delayed correct, incorrect, and never-settled cases. Each settings workflow submitted once. A separate cancellation test stopped during readiness after one POST and retained the last observed loading state. The inventory mismatch reproduced in read-only replay; the settings mismatch was not replayed because it depended on a submission.

The first broader run recorded **88 passed and one failure**. A clean inventory trial observed the correct terminal text but its last full browser snapshot overran the 1,500 ms readiness window before collecting enough quiet samples. The trace in `.local/upgrade-phase1-regression` records a 3,365 ms wait and the unmet quiet interval. The implementation now samples in a single bounded page operation per poll, caps that operation by the remaining window, and resets stability across a missed sample. It preserves the configured timeout and quiet interval. The broader run passed the existing dashboard cursor assertion once. The cursor check was left out of the follow-up focused suite.

The post-fix integration suite passed **51 tests**, including existing browser recovery, full-stack verification, replay and scoring tests. Its readiness evidence was:

| Local run | Fixture condition | Execution and objective | Observed wait |
| --- | --- | --- | ---: |
| `run_92d7fb248fbf` | Inventory, correct terminal result | Finished, pass | 579 ms |
| `run_1d5d922e67e4` | Inventory, incorrect terminal result | Finished, fail. Read-only replay reproduced the mismatch. | 572 ms |
| `run_c2895742f973` | Inventory, loading never completed | Finished, inconclusive | 1,500 ms |
| `run_ebb1aedcb1cb` | Settings form, correct terminal row | Finished, pass | 618 ms |
| `run_be910e904ff2` | Settings form, incorrect terminal row | Finished, fail. The submission was never repeated. | 620 ms |
| `run_4c5bee1ae61c` | Settings form, loading never completed | Finished, inconclusive | 1,500 ms |
| `run_42e155b199bc` | Settings form, cancellation during wait | Cancelled, inconclusive. Last loading observation retained. | 156 ms |

These reports are under `.local/upgrade-phase1-bounded-sampling`. A separate offline check passed 21 tests with 7 Chromium cases skipped. The scorer rejected a copy of terminal evidence whose trigger action was absent from the matching trace. The final readiness-only suite passed **9 tests**, including the seven real Chromium cases, on the completed Phase 1 code. It did not rerun the dashboard pointer assertion.

### Regression commands

```powershell
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_readiness.py tests/test_upgrade_contracts.py --tb=short --basetemp .local/upgrade-phase1-focused
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_readiness.py tests/test_upgrade_contracts.py tests/test_phase_a.py tests/test_phase_c.py tests/test_phase_d.py tests/test_phase_e_targets.py tests/test_dashboard.py tests/test_dashboard_browser.py tests/test_experiments.py tests/test_evaluation_freeze.py tests/test_rate_limits.py tests/test_telegram.py --tb=short --basetemp .local/upgrade-phase1-regression
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_readiness.py tests/test_upgrade_contracts.py tests/test_phase_c.py tests/test_phase_d.py tests/test_experiments.py --tb=short --basetemp .local/upgrade-phase1-bounded-sampling
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_readiness.py --tb=short --basetemp .local/upgrade-phase1-final
```

The [Phase 0 progress record](upgrade-phase-0-progress.md#verification) preserves the intermittent cursor-preview failure. It remains an open preview reliability issue even when its existing assertion passes. Phase 1 leaves the preview implementation and assertion unchanged.

## Remaining limits

- Signals are sampled in the current top-level document. The loading predicate observes visible ARIA busy state and document readiness. Custom indicators without an appropriate semantic signal need a reviewed stable projection or control condition. The quiet interval measures sampled stability.
- The table projection covers simple native tables with a single header row. It makes no claim about visual grids without table semantics, offscreen paginated results, nested content, complex headers, or continuously mutating values past the wait limit.
- Verification here uses Chromium with controlled fixtures and deterministic scripts or provider doubles. The public cohort, revised seal, independent API continuation, OpenAPI updates, generic logout and database cardinality are later work. No final benchmark or live provider trial was launched.
