# Session progress through Phase D

The [QA Playground handoff](qa-playground-handoff.md) records the latest public suite. The [earlier public-site search](public-site-search-progress.md) preserves Toolshop evidence and the original candidate research.

## Implementation and evidence

| Phase | Implemented and verified |
| --- | --- |
| A · Reproduce/stabilize | Windows Python/Chromium/PostgreSQL setup, real three-build baseline, shared preflight, task authentication permissions, actual form-validation message, state outage reports, exit codes, differentiated cleanup, dashboard initial masked frame and local Groq settings. Original dashboard integration failed because the frame endpoint returned 404, then passed after stabilization. Phase A integration-enabled suite reached 43 passes. The later retry-specific unit run had 38 passes and six opt-in skips. |
| B · Architecture | `contracts.py`, `schemas.py`, `task_adapter.py`, `task_rules.py`, `browser_adapter.py`, `storage.py`, `runner.py` and `reporting.py` established shared contracts, verified capabilities, an independent file store, task-tool compatibility, dynamic prerequisites and evidence-linked reports. The Chromium catalog case ran from a clean working directory without task credentials, databases or source. It also tested failed prerequisite behavior. Fixed dashboard discovery of browser evidence; directly verified historical and current reports. Full suite: 49 passes. |
| C · Generic browser workflow | `workflow_contracts.py`, `browser_actions.py` and `browser_workflow.py` added semantic observations, per-observation references, approved UI actions, model planning and review, dependency-aware browser/authentication execution, deterministic verification, isolated browser sessions and bounded recovery. `cli.py` exposes `plan-browser` and `run-browser --approve`. `tests/phase_c_sites.py` and `tests/test_phase_c.py` cover native and JavaScript fixtures, successful workflows, failure/blocked outcomes, stale references, cancellation, no progress and uncertain POST without duplication. The last full integration-enabled suite after cleanup/reporting changes passed all 54 tests. |

Read [Phase A](phase-a-progress.md), [Phase B](phase-b-progress.md) and [Phase C](phase-c-progress.md). These local copies correspond to `docs/phase-a-progress.md`, `docs/phase-b-progress.md` and `docs/phase-c-progress.md` in the repo. Older Phase A and B copy statements about generic capabilities refer to their checkpoints; Phase C supersedes those limits for browser planning and execution. [Phase D](phase-d-progress.md) records the delivered scope and deferred criteria.

## Key run outcomes

| Run or comparison | Result |
| --- | --- |
| `run_6b2f95e1b407` → `run_967c1951cbd6` | A full live task run hit HTTP 400 after six passes. Bounded retry handling and sanitized provider diagnostics were added. The rerun passed nine, matched 17 model tool calls, completed diagnosis and left zero run-owned rows. |
| `run_5a74dd9e088d` | B browser-only checkpoint passed two real observations/assertions and wrote file-backed evidence. |
| `run_2ddfa7d57163` | B live auth regression passed two. This is a scoped check of the extracted adapter. |
| `run_6105dfc237f4` → `run_897d76cf1883` | B default three-retry full workflow passed six and left three blocked by tool-generation rejection; cleanup passed. Six-retry one-off rerun passed all nine and completed diagnosis and cleanup. |
| `evaluation_680f6b8ff0` | Fixed suite clean 9 pass, visibility 7 pass with expected `TASK_PERSISTENCE` and `TASK_EDIT` failures, ownership 8 pass with expected `OWNER_ONLY_EDIT` failure. All 27 verdicts linked to evidence. Injected failures reproduced with matched source and all cleanup passed. |
| `run_d915750e0d68` → `run_5407e453cc23` | First C library attempt stopped at no progress after repeated fills. Added filled-state feedback without capturing input values. Rerun used six live browser actions, passed the confirmation and submitted once. |
| `run_841cbd0b9645`, `run_630c3569fdca` | Studio originally made one login POST then HTTP 429 blocked assertions. Quota recheck requested an 864.25-second wait, exceeding the 60-second cap. No POST on that recheck. |
| `run_93e053eee6dd`, `run_a26685775ac6` → `run_10cc7dadbdd1` | Studio fallback attempts hit no-progress on repeated fill and rejected actions after valid page evidence. Added already-applied fill detection and deterministic evaluation of a matched observation after a rejected/stalled follow-up. Final live run on Groq GPT-OSS 20B passed member and isolated guest assertions, eight traced model calls, one login POST and browser closure. |
| `run_7f6f8674dbf3` → `run_050dc9566c75` | First high-level library draft on GPT-OSS 20B was invalid; a GPT-OSS 120B draft was accepted after adding only click permission at review. The first execution timed out before browser observations or model actions. The rerun passed confirmation with nine traced live calls and one reservation at North with reminders enabled. The fixture retained it until teardown. |

Manual plan corrections were confined to explicit submit permission for Studio's JavaScript login during review, and click permission in the high-level library plan. The high-level library objective omitted click-by-click instructions and supplied test data and expected confirmation separately. Saved evidence was rechecked after report changes. No provider credentials were printed or included in the reviewed evidence artifacts. The [sanitized summary](evidence-summary.json) preserves selected verdict counts, model labels, cleanup classifications and fixture checks if the old ignored artifacts are unavailable.

## Verified boundaries and unresolved claims

- The Phase C 54-test suite was deterministic with real Chromium and PostgreSQL integration fixtures, independent of live provider runs. Expected seeded failures are intentional findings. Current non-LLM runs report `NOT_REQUESTED`; historical files retain their original labels. `pip check` and `git diff --check` passed.
- Closing the Studio contexts passed. Server-side session revocation is unverified, and application-data status is unresolved. The observed login POST establishes session activity. It provides no evidence of a business record. The library's business record was intentionally retained in the in-memory fixture. The runner did not issue removal.
- Live provider evidence covers the named runs. It does not establish performance across the final benchmark, sustained quota, CAPTCHA/MFA automation, arbitrary websites, or generic API/database verification and replay. Generic dashboard plan controls remain future work.
- Phase D reached its checkpoint. Phase E is planned and has not begun. See [remaining work](remaining-work.md).


## Phase D closeout

- Optional reviewed `run-browser --verification` profiles add deterministic API and PostgreSQL checks, typed evidence evaluators, bounded fresh-context replay, matching-source inspection and configured run-owned cleanup. See `qa_poc/deep_contracts.py`, `deep_verification.py`, `evaluators.py`, `replay.py` and `source_verification.py`.
- The final suite passed 61 integration-enabled tests. Catalog and dispatch use unrelated schemas and PostgreSQL data models. Library supplies a third verified browser replay case. The original three-build comparison `evaluation_ee3b8e3680` passed with 9 clean passes, 7 passes and 2 expected visibility failures, 8 passes and 1 expected ownership failure, and cleanup on every build.
- Live dispatch `run_a4e91da8f282` used Groq Qwen with three retries, a 60-second wait cap, no SDK retries, a 600-second run limit and 60,000 model tokens. Seven model tool calls matched browser execution. The UI/API/DB checks passed for the created record. The seeded display mismatch reproduced, with a reviewed source hint and matching version. Missing API data stayed inconclusive. One POST and one conditional cleanup request removed the owned record and preserved the unrelated one. Deterministic verifier/replay/cleanup evidence is separate from the live tool decisions. The run predates the final specialist-log labels and tracking artifact.
- D4 repeat-auth/mutation replay, general OpenAPI conformance and independent causal verification remain outside the verified scope. Studio's historical server-session revocation remains unverified and application-data status unresolved. See [the acceptance reconciliation](phase-d-progress.md) and [Phase E execution plan](phase-e-execution.md).


## Latest Phase E evidence

The [revised evaluation release record](evaluation-release-progress.md) supersedes readiness statements about the pending hosted diagnosis and former 450-slot packaging. It records live Groq diagnosis, ordinary signed-out access rejection, revised staging and seal verification, and the external inputs still owed.

The evidence below retains its original evaluation context. The [approved scope decision](evaluation-scope-decision.md) supersedes the original portal and trial-count requirements. See [Upgrade Phase 0](upgrade-phase-0-progress.md) for contracts, [Upgrade Phase 1](upgrade-phase-1-progress.md) for readiness and table projections, [Upgrade Phase 2](upgrade-phase-2-progress.md) for independent API execution and response contracts, [Upgrade Phase 3](upgrade-phase-3-progress.md) for cardinality and the remaining logout evidence gaps, and [Upgrade Phase 4](upgrade-phase-4-progress.md) for diagnosis and report verification.

See [development progress](../docs/phase-e-progress.md), the [benchmark procedure](../docs/phase-e-benchmark.md) and the [evidence pack draft](../docs/phase-e-evidence-pack.md). The older pilot, readiness pilot and live runs are local ignored artifacts. Transfer reviewed evidence separately from source and keep the evaluator inputs inaccessible to the runner. Phase E remains open.

The follow-up to published baseline `c41a008` audited the 25 cases, verified 15 clean first-party drafts, tightened package parity and evidence scoring, and passed 81 integration-enabled tests. See the [case review](../docs/phase-e-case-review.md), [contributor assignment](../docs/phase-e-contributor-assignment.md), [runbook](../docs/phase-e-launch-runbook.md), and [pilot-based estimate](../docs/phase-e-resource-estimate.md). The final seal and campaign remain on hold.

The follow-up to `fec860a` verified all five bundled-task objectives through the generic fixed runner. It records old-session rejection, reload, independent account visibility, UI/API/PostgreSQL consistency, and conditional removal that preserved an unrelated row. The five plans can be generated with the existing draft tool. The portal contributor still owes the versioned independent target and five jobs. The evaluator still owes private variants and truth, deployed reset/approval receipts and access-isolation evidence. See the [current verification and candidate digest](../docs/phase-e-progress.md#bundled-task-generic-candidate-verification).

The separate [SauceDemo public-site rehearsal](../docs/phase-e-public-site.md) passed live login and cart persistence/removal. It preserves two initial navigation blocks and the post-fix result. The read-only timeout change passed 14 targeted tests and needs a fresh candidate wheel before sealing. This supplemental evidence supplies no independent portal or private seeded truth.
