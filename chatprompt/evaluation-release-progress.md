# Revised evaluation implementation and readiness

This record follows the [approved scope decision](evaluation-scope-decision.md). The historical 450-slot matrix, first-party pilots and legacy seal remain available. The revised campaign has **453 distinct slots** before the separate historical reference and development runs. A test package generated in a temporary directory for regression does not constitute an approved release.

## Verification updates

| Gate | Evidence |
| --- | --- |
| Task Lab normal logout | `run_6fab2b1eebc7` used the generic runner and verified the signed-out browser received HTTP 401, the exact prior session-store record changed from one to zero, and an unrelated session survived. The API read used the browser's current cookie state. The store audit used the prior record's lookup key and retained no credential in the report. |
| Outstanding Phase 3 cases | Direct rejection using the prior credential and a deployed negative logout case remain unverified. Existing synthetic scorer evidence distinguishes a retained server record from cleared browser state. The historical Studio cleanup and revocation limits remain open. |
| Hosted diagnosis | `run_c5ca8fd8e767` and final-code `run_230e9d1c031a` used configured Groq `qwen/qwen3.8-27b`, reasoning effort `none`, at most 75 seconds, 12 actions, 5,000 model tokens, zero provider and SDK retries and a five-second retry-wait cap. Groq selected `public_status` from two local approved GET discrepancies in each run. The traces recorded a provider tool-call ID and 365 input plus 32 output tokens per run. Both deterministic replays reproduced the mismatches. Only the ordering came from the model. |
| Public documentation and development preflight | Both practice pages returned 200 in Chromium. All five fixed-mode, evidence-backed development cases passed. The table expectations reflect the observed public dataset and need rechecking at reviewer approval. Scheduling suitability and evaluator signoff remain open. See [login cases](https://practicetestautomation.com/practice-test-login/) and [table cases](https://practicetestautomation.com/practice-test-table/). |

The fixed preflight used 30 seconds, 15 actions, real Chromium and no model calls. Reports and attempts are under `.local/release-public-preflight`. Each opened a fresh browser context. Context cleanup passed, and no application POST was observed. These are public functional checks and contribute no known-defect scores.

| Public case | Run | Assertions passed | Seconds |
| --- | --- | ---: | ---: |
| Successful login, confirmation, and visible Log out control | `run_fdc0b4aa4abd` | 3 | 10.71 |
| Invalid username | `run_a290dc8c77ab` | 1 | 14.57 |
| Invalid password | `run_10526ae076ca` | 1 | 9.64 |
| Java filter | `run_6a378e70fd57` | 1 | 8.87 |
| Numeric enrollment sort | `run_271a55fd583b` | 1 | 5.81 |

## Package preparation

[Release policy](../qa_poc/evaluation_release.py) and [tests](../tests/test_evaluation_release.py) cover 360 controlled jobs, 45 public jobs and 48 additional single-operator jobs. The independent schedule links the 48 existing controlled live specialist slots to the extra single-operator slots. Each comparison pair uses the same reviewed launch, tools, seed and budgets. The specialist sees recent decisions for its own role. The single operator sees recent decisions across roles. Both use the same bounded summary format and deterministic verdicts.

The evaluator stages opaque jobs from approved templates. Public packages contain approved functional expectations. Seeded variants, truth, observed failure signatures and pairing stay evaluator-side. A new package must pass its versioned validation before a marker and per-cohort seals can be published. The runner checks configuration, code digest, job hashes, and the release marker. The maximum permitted counts and historic grades are unchanged from the approved revised scope. An access receipt records a real denied-read test run under the actual runner principal. The program can verify the receipt file and declared coverage. The independent evaluator establishes who ran the check and what the deployed access controls actually enforce.

The [release runbook](../docs/evaluation-release-v2.md) gives the exact commands and package contract. No final evaluator schedule, private truth, seals, or benchmark attempts were produced on this laptop.

The release candidate is the working tree on `main` over `80c0528`. Its measured package, dependency and Python digest is `29c92a863e6b6a395ff071fbc82263bf9ffbc95d53226b85107dd1b42af9b180`. A real release seal must recompute it. The open working tree includes earlier upgrade changes. The real dry check exited before sealing because the evaluator schedule, reviewed receipts and truth were absent. The synthetic package test validated all 453 staged slots, marker-gated job verification, preservation of missing comparison outcomes, and rejection of altered pair settings or missing isolation evidence.

The integration-enabled broad suite in `.local/release-regression` passed **143 tests**, with the opt-in hosted smoke skipped there and verified separately. The suite included the bundled three-build comparison and the historical preview checks. After trailing packaging changes, the final focused evaluation and scorer run in `.local/release-package-final` passed **14 tests**. The 20 controlled draft shapes and their assertion mappings were also checked with placeholder URLs and a synthetic booking profile. That check does not approve the deployment or any template.

| State | Work |
| --- | --- |
| Ready for reviewer use | Versioned scheduling, opaque staging, dry validation and seal code, same-tool layouts, offline controlled/public/single scorer inputs, five unapproved public candidates and the controlled coverage-mapping option. |
| Blocked by deployment or evaluator input | Four controlled deployment URLs and a reviewed booking profile, real fixture/reset receipts for both conditions, 20 approved controlled templates, reviewer approval of public templates and preflight, independent truth and signatures, actual access-isolation receipt, second-laptop reproduction, scoring review and provider resource approval. |
| Pending final measurement | All 360 controlled, 45 public and 48 extra single-operator trials, matched before/after measurements under reviewed settings, acceptance scores, final academic evidence and submission. |

## Development commands

```powershell
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_phase_e_tasks.py --basetemp .local/release-logout
$env:QA_LIVE_DIAGNOSIS = '1'
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_upgrade_diagnosis.py::test_hosted_diagnosis_prioritizes_a_real_replay --basetemp .local/release-live-diagnosis
Remove-Item Env:QA_LIVE_DIAGNOSIS
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_evaluation_release.py tests/test_evaluation_freeze.py tests/test_experiments.py --basetemp .local/release-validation-final
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests/test_evaluation_release.py tests/test_evaluation_freeze.py tests/test_experiments.py --basetemp .local/release-package-final
.\.venv\Scripts\python -B -m pytest -q -p no:cacheprovider tests --basetemp .local/release-regression
```
