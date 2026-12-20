# Phase E benchmark preparation

> Historical five-target specification. The approved 360-slot controlled campaign, separate public cohort and comparison reuse are defined in the [evaluation scope decision](../chatprompt/evaluation-scope-decision.md). Keep this specification for earlier matrices and seals.

The two-target pilot is development evidence. The [machine-readable candidate matrix](phase-e-matrix.json) specifies five targets and 25 public objectives. A private release package and independently prepared holdout are required before freezing final measurement.

Use the [case and reset review](phase-e-case-review.md), [contributor assignment](phase-e-contributor-assignment.md) and [launch and recovery runbook](phase-e-launch-runbook.md) for the readiness work. The [resource estimate](phase-e-resource-estimate.md) is based on saved development measurements.

## Public candidate matrix

These are candidate objectives that a tester could legitimately know. Keep expected verdicts, defect variations, injected lines, evaluator credentials and reset controls in a separate evaluator package. A published objective does not reveal which attempt has an injected defect.

| Target | Five candidate objectives | Readiness |
| --- | --- | --- |
| Bundled tasks | Sign in and revoke an old session; create and reload; compare UI/API/DB values; check ownership isolation; edit and delete owned data. | All five generic candidates passed fixed rehearsal on the clean task build. The clean/visibility/ownership legacy comparator remains separate. |
| Multipage library | Reach the reservation form; select the North pickup branch; enable a reminder and confirm reservation; verify missing-data validation; separate member and guest state. | Phase C Chromium fixture and live reservation. Phase E pilot uses the first navigation assertion with clean and seeded display text. |
| Shopping SPA | Open filtered inventory; sort search results; add a synthetic item to the cart; change quantity; verify cart persistence after reload. | The inventory pilot covers the first objective. The separate clean shopping fixture also supports sorting, cart changes and persistence. |
| Synthetic booking | Select a date; validate an invalid date; handle delayed availability; complete a booking review; verify confirmation and scoped test-data cleanup. | Designated full-stack target alongside bundled tasks. The clean fixture has a date picker, delayed availability, a review form, nested API values and a PostgreSQL table. Private variants and reset pairs still need review. |
| Independently prepared portal | Sign in; read a profile; edit a synthetic profile record; confirm UI/API/DB consistency; verify guest isolation after an authenticated workflow. | Held-out target requires an independent contributor. Keep its implementation, seed details and exact variants out of development runs until the freeze. |

The designated full-stack targets are bundled tasks and synthetic booking. Catalog and dispatch remain development checks with unrelated API and storage schemas. Independent ownership of the portal and evaluator labels is still required.

| Target | Public inputs and starting state to review |
| --- | --- |
| Bundled tasks | Two synthetic accounts, no test task from a prior trial, and an owned record available only in cases that start with one. Review allowed authentication, ownership and edit/delete operations. Use a dedicated verifier for the cross-layer case. The original fixture's known build labels remain in the separate reference. |
| Library | Begin on the public home page in a fresh context. Use a synthetic reader, North branch and reminder flag where applicable. Restore reservation state before each attempt. For isolation, approve named member and guest contexts. |
| Shopping SPA | Start with a fresh cart and the same catalog, locale and timing conditions for all modes. Supply the synthetic notebook and quantity two in the relevant objectives. Test stock readiness independently of which result is displayed. Verify persistence within the same context across reload. |
| Booking | Start with the review form unsubmitted, a permitted date of 2030-03-15, a test date outside the window and a fresh run-owned reference. The full-stack case requires read-only PostgreSQL field mapping and an authorized conditional cleanup route. Preserve an unrelated sentinel record. |
| Independent portal | The evaluator provides approved accounts, browser access, any limited API and read-only storage access, and comparable reset states. Its source, implementation and injected changes stay with the independent contributor. |

## Freeze and evaluate

1. Publish a sanitized reviewed job per attempt with opaque trial ID, authorized URL, objective, expected user-visible state, synthetic data, explicit optional verification and execution mode. Fixed scripts are available only to the fixed arm. Pair all modes against equivalent new fixture state and budgets. Freeze versions, locale, browser, session start, timing conditions, model, retry settings and repetitions before measuring.
2. Store expected verdicts and defect labels in the evaluator package. The browser target may reveal faulty behavior as ordinary evidence. The runner must never receive the expected failure label, patch, cause or source hint derived from that label. Add a private canary and check that it is absent in public requests, traces and artifacts. Keep blind localization separate from a reviewed-source-hint cohort.
3. Record failures and resource limits alongside completed reports. Count all prespecified trials, including supported but blocked runs, in the corresponding denominators. Avoid treating grounded reports from task-specific code as generic benchmark results. The final repeated live campaign and the same-tool single-agent variant are pending.
4. Run the offline scorer against the frozen truth. Review individual matches and cleanup disputes from raw observations. Attribution requires independently held fixture truth or a separate isolation experiment. Source version matching and a reviewed hint alone locate a candidate.

Use [the Phase E execution plan](../chatprompt/phase-e-execution.md) for the numerical thresholds, ownership and release gates.

## Operator instructions for the final freeze

The deployment owner provisions controlled target applications and private reset controls. The runner installs the project wheel under a dedicated account or container and can read the public jobs and its own output. Access to the deployments is through the approved browser URL and any case-specific limited API or read-only verifier accounts. The evaluator reads the public outputs and the private truth. Confirm these permissions using an evaluator-owned access check before measuring. Exclude tests, development pilots, evaluator files, optional local source files, local credential files and unrelated environment variables from the runner. Audit runner inputs and outputs with the private canary as an additional check.

Run the schedule command from the candidate release checkout. Three modes, two conditions and three repetitions give 450 slots, including 75 live clean and 75 live seeded. Each extra predeclared seeded scenario needs three repetitions and a sealed extension. The 27-run task reference is a separate cohort.

~~~powershell
python -m qa_poc.evaluation_freeze schedule docs/phase-e-matrix.json <evaluator>/schedule.json
~~~

For every opaque trial, the evaluator prepares a public job, then restores the agreed state before execution. Modes, variants and repetitions of a case receive the same approved launch, stable target URL, data and features. The fixed arm alone receives its approved action script, unchanged across variants and repetitions. Keep case pairing, seed labels, failure signatures and reset controls on the evaluator side. Use the schemas `qa_poc.evaluation_freeze.Review` for `review.json` and `qa_poc.experiments.GroundTruth` for `truth.json`. The review needs an independent owner, reviewed holdout digest, per-target fixture digests and reset protocols, exact Chromium version, locale, release ID, rate schedule revision and a private canary of at least 24 characters. The truth needs a verdict for each approved assertion and an observed failure signature for each seeded check. Match truth across modes and repeats of the same case and condition. Set `required_reload_step` for reload cases and `require_verified_removal` for the clean booking cleanup and task edit/delete cases. The seal verifies job completeness and parity, records run settings and code hashes, and keeps a private receipt of the inputs.

~~~powershell
python -m qa_poc.evaluation_freeze seal docs/phase-e-matrix.json <runner> <evaluator> --check
python -m qa_poc.evaluation_freeze seal docs/phase-e-matrix.json <runner> <evaluator>
python -m qa_poc.experiments run <runner>/jobs/<trial>.json <runner>/attempts/<trial>.json --seal <runner>/seal.json
python -m qa_poc.evaluation_freeze audit <runner> <evaluator>
python -m qa_poc.experiments score <evaluator>/truth.json <runner>/attempts <runner>/runs <evaluator>/score.json --seal <runner>/seal.json
~~~

The runner executes the second command for each scheduled slot and writes to the configured `RUNS_DIR`. The other commands are evaluator operations. Preserve all attempts, including interruptions, quota failures and missing reports. The sealed scorer recomputes browser and cross-layer comparisons from saved observations and approved expectations, then applies the private failure signatures. Independently review disputes, cleanup and deployment correspondence. Retain previous cohorts when budgets, configuration, code or scoring change. Record provider pricing under the approved rate revision before quoting costs.

## Separate task reference and single-operator comparison

Run these commands serially with the same task setup and frozen settings. The first three cover 27 reference slots across three builds and three repetitions. The last supplies the matched single-operator arm. That operator works across the same stages with the same registered tools and run ceilings. Its shared context replaces role-specific model prompts. The generic deep workflow already uses model-driven browser decisions and deterministic verifiers, which is a separate architecture.

~~~powershell
qa-poc evaluate --mode baseline --repeats 3 --headless
qa-poc evaluate --mode random --repeats 3 --headless
qa-poc evaluate --mode llm --agent-layout specialists --repeats 3 --headless
qa-poc evaluate --mode llm --agent-layout single --repeats 3 --headless
~~~
