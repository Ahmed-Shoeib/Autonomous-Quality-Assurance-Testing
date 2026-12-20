# Phase E progress

> The [evaluation scope decision](../chatprompt/evaluation-scope-decision.md) replaces the earlier portal and 450-slot gates discussed below. The measurements and attempt records retain their original context.

See the [current release readiness](../chatprompt/evaluation-release-progress.md) and [version-two runbook](evaluation-release-v2.md) for the prepared cohorts, live diagnosis evidence, and gates that still need external verification.

Phase E is in progress. The dashboard acceptance paths and the readiness correction have development evidence. The independent final benchmark, second-laptop reproduction and submission remain open.

## Implemented and verified

- **E1, dashboard entry.** QA Studio links to `/browser-workspace`. The page accepts a target, objective and expected outcomes, drafts a plan, and lets the operator review or replace it before explicit approval. The dashboard dispatches the approved run to its existing worker, with stopping and run status. Credentials are resolved from local environment aliases and never rendered into plan JSON. Optional Phase D verification uses the approved profile. Browser-only setup can start without the task databases. The worker integration runs real Chromium with a local provider test double.
- **E2, reports.** The workspace shows actual versus expected outcomes, evidence links, action provenance, replay classification, reviewed source hints and separate session/business-data cleanup. The historical report API stays in place. Reviewed browser runs show live views alongside saved evidence.
- **E3, benchmark preparation.** The [candidate matrix](phase-e-benchmark.md) defines five objectives per target. The reproducible development pilot has a multipage library and an asynchronous inventory page, with clean and seeded conditions and a fresh local server on each trial. The complete five-target benchmark and independently prepared holdout remain pending.
- **E4, baseline and scorer.** Public runner jobs validate a reviewed plan and comparison mode. Fixed mode receives approved actions; random mode samples approved actions with a seed; live mode uses the model. The scorer is a separate offline command. It requires evidence for conclusive verdicts, includes missing planned trials, and gives detection credit only if a failure matches the sealed observed signature. A different failure counts as a false positive and leaves the seed undetected.
- **E5, pilot live evidence.** Ran two fixture conditions per application and all three modes. The first attempt remains in the record. It found standalone HTML buttons were incorrectly treated as form submits. After correcting detection of buttons with no form, the second attempt completed. No final threshold or single-agent ablation is claimed.
- **E6, local regression.** The first full Phase E regression found a Windows state replacement permission error while the dashboard polled. Added a bounded retry for Windows sharing/access errors and a deterministic contention test. The integration-enabled suite passed all 67 tests after the fix, including the task comparison and dashboard stop test. The offline scorer's stricter failure-signature checks also passed targeted unit tests. Dependency consistency, JavaScript syntax and Git whitespace checks passed. The second-machine verification remains pending.
- **E7, submission.** The benchmark prep and handoff record the release gates and claims. The final academic evidence pack and demo depend on the frozen benchmark, final regression and team review.

## Running and scoring a pilot

~~~powershell
.\.venv\Scripts\python scripts/phase_e_pilot.py .local/phase-e-next-pilot --include-live
~~~

Use a fresh output directory. Omit `--include-live` for fixed and random only. The evaluator parent defines truth and uses disposable test servers. The runner child starts with just the approved job and local provider settings. The private evaluator directory is outside the runner working directory; its fixture predictions are absent from public jobs and prompts. This is a process/input separation, without a filesystem sandbox. For a final independent run, give the deployed runner no read access to evaluator storage. The pilot emits an attempt manifest, public run evidence and an offline score. The scorer also accepts:

~~~powershell
.\.venv\Scripts\python -m qa_poc.experiments score <private-truth.json> <attempt-dir> <runs-dir> <score.json>
~~~

For the local dashboard, start `qa-poc dashboard` and select **Reviewed browser runs**. Add optional credentials and profile using locally configured aliases. The dashboard accepts credential references under `QA_BROWSER_`, `QA_VERIFIER_` and `QA_STAGING_`. Review all inputs before approving a launch.

## Pilot record

The [first attempt](../.local/phase-e-pilot/evaluator/score-with-signatures.json) and [corrected attempt](../.local/phase-e-pilot-rerun/evaluator/score-with-signatures.json) were scored from saved reports against separate signature files. No attempt was dropped or rerun selectively. Each attempt has 12 trials. These are small development samples.

| Corrected mode | Clean objectives | Seeded detects | False positives |
| --- | ---: | ---: | ---: |
| Fixed | 2/2 | 2/2 | 0 |
| Seeded random | 0/2 | 0/2 | 4 |
| Live model | 2/2 | 1/2 | 0 |

The live model detected the seeded library display failure. On the async inventory defect it repeatedly clicked and waited after a delayed status message, then stopped inconclusive at the no-progress bound. That trial counts as a missed seed. Clean library and inventory pilot cases passed through actual model tool calls. Scoring, evidence comparisons and cleanup were deterministic. Live settings were Groq `qwen/qwen3.8-27b`, three allowed retries, 60-second wait cap, zero SDK retries, 600 seconds, 60 actions, and 60,000 model tokens. Seeded random used seed 11. Per-attempt limits, duration, usage and provider events are in the ignored artifacts.

## Readiness investigation and repeat pilot

The original live inventory miss, `run_62a31617f76d`, had a result on the page. The agent repeatedly waited for the passing text, so the wrong terminal status could not satisfy the wait. The generic plan now supports reviewed readiness conditions independent of expected results. Browser observations include visible non-busy status text. The executor gates checks, verifies the actual value after waiting and leaves unmet gates inconclusive. Replay also checks readiness before confirming a mismatch.

The four historical random false positives were premature verification. Library runs `run_7a213be0d45b` and `run_aa25358118a5` asserted reservation content from the sign-in page. Inventory runs `run_8c16c1fe1f61` and `run_c59f106c10eb` asserted before any stock result appeared. Neither type provided evidence for the claimed application defect. The original attempt and its four false positives remain in the historical score.

| Readiness rerun mode | Clean objectives | Seeded detects | False positives | Inconclusive |
| --- | ---: | ---: | ---: | ---: |
| Fixed | 2/2 | 2/2 | 0 | 0 |
| Seeded random | 1/2 | 1/2 | 0 | 2 |
| Live model | 2/2 | 2/2 | 0 | 0 |

The live seeded inventory run `run_79b909f060c4` used actual model tool calls to click Show stock and wait for the status. The deterministic assertion evaluated the visible alternate result against the approved expectation. Live cases used Groq `qwen/qwen3.8-27b`, reasoning effort `none`, three provider retries, at most 60 seconds per retry wait, zero SDK retries, 600 seconds, 60 actions and 60,000 model tokens. Random seed stayed 11. The [new score](../.local/phase-e-readiness-pilot/evaluator/score.json) is separate from both earlier attempts. These four trials per mode cannot establish final precision, recall or completion.

## Dashboard end-to-end acceptance

- Deterministic worker tests exercise a real dashboard request and approval, subprocess, Chromium and authenticated member/guest contexts. The full-stack Dispatch test also runs reads against PostgreSQL, resolves API and source evidence, verifies artifact links, removes the owned row and preserves an unrelated row. These tests use a local provider HTTP test double.
- The first live Studio run `run_d9e1d9103da2` submitted after four rejected choices and hit the no-progress bound before its delayed result appeared. Member was inconclusive, guest blocked. Booking `run_e8a0da6091f4` passed availability, repeatedly chose click for a submit control, and left review inconclusive and dependent checks blocked. No tracked booking was submitted in that attempt. The attempts remain in `.local/phase-e-live-dashboard`.
- The execution fixes preserve the single authorized request and register a bounded response listener before clicking. A completed submission starts a fresh observation window. A proposed click on a native submit control gives explicit feedback to use the reviewed submit action. Deterministic verification after waiting now gets its own action ID so its evidence survives the next step.
- Live Studio rerun [`run_097cba384c81`](../.local/phase-e-live-dashboard-rerun/runs/run_097cba384c81/report.md) passed the authenticated member and isolated guest assertions. The fixture observed one login POST and the runner closed two browser contexts. Server-session revocation is **not verified**. Application-data disposition remains **unresolved** in the report. The POST authenticates the member and does not establish creation of a business record.
- Live booking rerun [`run_e2045c8080b9`](../.local/phase-e-live-dashboard-rerun/runs/run_e2045c8080b9/report.md) passed availability, review and confirmation. Configured deterministic reads agreed on the booking day in the API and PostgreSQL. Application cleanup reported `REMOVED` and verified absence. The evaluator separately queried the fixture and observed the run-owned row absent and the unrelated row still present. Of two authorized POST attempts, review was transient and only one was a tracked business submission.
- The dashboard live attempts used the same Groq settings and budgets as the readiness pilot. Their plans were explicitly reviewed; the rerun used the same goals, with the generic execution fixes above and no increase in provider retries or budgets. The fixed and scripted tests remain separate from the live results. Run the development smoke with `python scripts/phase_e_dashboard_smoke.py .local/<new-output-directory>` from an activated environment with Chromium and PostgreSQL.

| Live dashboard run | Model call IDs matched to tool events | Provider HTTP 400 | HTTP 429 |
| --- | ---: | ---: | ---: |
| Initial Studio | 7/7 | 1 | 0 |
| Initial booking | 8/8 | 2 | 9 |
| Studio rerun | 7/7 | 0 | 0 |
| Booking rerun | 7/7 | 1 | 6 |

Provider rejections and throttling remain visible in the traces. Both initial attempts had execution issues after successful provider responses. The reruns retained the configured ceilings.

## Evaluation preparation

The [public matrix](phase-e-matrix.json) identifies 25 objectives, with bundled tasks and synthetic booking as the full-stack targets. Development fixtures cover the library form plus validation, async inventory and cart, and booking with review, storage verification and scoped cleanup. The private fixture resets, defect variants and approved trial jobs still require evaluator review. The portal is awaiting an independent contributor. Existing public task mutations and development variants are references for setup, with final defect ground truth held separately.

The [evaluation procedure](phase-e-benchmark.md) documents the 450-slot schedule, package seal, paired comparison jobs, access boundary, private canary audit and offline evidence recomputation against the reviewed plans and separately held signatures. The legacy task runner records all prespecified slots and preserves blocked cases as such. The same-tool single-operator arm is implemented and has deterministic model-double coverage. It retains the role-stage scheduler and tool schema. The comparative live measurement is pending. Candidate package validation does not establish independent ownership or enforce the file permissions for the deployment account.

The runner wheel inspection found only distribution metadata and the `qa_poc` package. An import from the unpacked wheel in an isolated working directory produced the same code and dependency digest as the checkout. The 450-slot synthetic seal test exercised drift and missing-trial rejection and detected private-canary leakage in a synthetic runner artifact. The schedule command also produced 450 provisional slots, including 75 clean live slots, in a local evaluator directory. Deployment access checks still require the actual private files and accounts.

## Reproducibility so far

This laptop used Python 3.14.11, Playwright 1.65.2 and PostgreSQL 17.6. Dependency consistency, Git whitespace and dashboard JavaScript syntax checks passed. The first development full-suite attempt lacked Git on PATH and had an intermittent delayed Studio result. After restoring Git, the intermediate run passed 76 tests. One subsequent run found an assertion expecting the earlier trace message after the feedback change; the message prefix was restored and the expanded suite rerun. See [setup and transfer](../chatprompt/setup-on-new-laptop.md) for the separate second-laptop gate.

The current integration-enabled development suite passed **79 tests**. The [three-build regression](../.local/phase-e-current-development/test_real_three_build_comparis0/evaluation_2cc11b7a84/comparison.json) verified nine clean task checks, two expected visibility failures and one expected ownership failure, with cleanup PASS on all three. The suite also passed the dashboard late-submission test, native date input and booking validation, cart persistence, sealed scorer and guarded replay regressions.

The December 17, 2026 development candidate is the working tree on `main` at base `f9d0e97`, with implementation and dependency digest `0a85290f32ec486f8e0ad01fefe14eaad578c401e2f924a1b2d603a9eed62581`, Chromium `159.0.8154.6`, locale `en-US` and the recorded Groq budgets. This identifies the local candidate for review. The release seal requires the independent deployment and completed evaluator inputs.

## Remaining gates

| Work package | Current gate |
| --- | --- |
| E1 Dashboard | Browser-only worker acceptance passed with a provider double. Authenticated and full-stack worker acceptance also passed with the live provider. |
| E2 Reporting | Assertion evidence, artifact links and cleanup distinctions verified in development. Release evidence coverage remains to be measured. |
| E3 Targets | Public matrix and two designated full-stack targets defined. Private variants, complete reviewed trial jobs, independent portal and evaluator access separation remain pending. |
| E4 Baselines | Three generic modes, sealed input checks and offline scorer exercised in development. Repeated benchmark execution and actual rate-schedule cost estimates remain pending. |
| E5 Experiments | Four live pilot trials and dashboard reruns provide development evidence. The sealed campaign, repeated task reference and single-operator comparison remain pending. |
| E6 Regression and reproducibility | Local development regression and package checks only. The release-candidate suite and second-laptop reproduction follow the frozen benchmark. |
| E7 Submission | Evidence pack draft available. Final metrics, team contributions, reviewer signoff and demonstration remain pending. |

Prepare the independent portal, evaluator truth and variants, review each approved job and confirm access isolation. Then freeze and run the complete repeated evaluation, 27-slot task reference and same-tool ablation. Record token usage, provider events, and costs under the agreed rate schedule. Run release regression and reproduce on a second clean laptop. Fill in the [draft academic evidence pack](phase-e-evidence-pack.md) and demonstrate the frozen results. The original completion criteria and thresholds still apply.

## Final evaluation readiness follow-up

The published development baseline is `c41a008` on `main`. The follow-up working tree changes evaluation preparation and scoring. Its implementation and dependency digest is `d21ac46c6f4a84a3d0ccf65a90086c345aaf7d956d5b52d1af2d79b3c8c42c9e`. The local rebuilt wheel has SHA-256 `d86dc3bec08bca954dd0d2b84e323eda7196def0e648517574cd8719849a1382`. Loading the wheel in a separate working directory reproduced the checkout digest. Review the deployed wheel and runtime again before sealing. Earlier development runs and the digest above the remaining-gates table identify the historical candidate.

- Reviewed all 25 objectives for usable job inputs, reset state and evidence requirements. Generated unapproved drafts for the five library, five shopping and five booking cases. All 15 completed through the fixed runner against fresh clean fixture instances. The [case review](phase-e-case-review.md) records five generic bundled-task gaps and five independently prepared portal cases still outstanding. The first-party rehearsal does not exercise deployed seeded resets, final mode parity or the complete benchmark.
- Strengthened the seal against launch drift across modes, conditions and repetitions, inconsistent private truth and fixed scripts, missing designated UI/API/DB profiles and unstated reload or booking cleanup evidence. `seal --check` validates without writing a seal. Sealed scoring checks attempt settings and seeds against the approved job and rejects one report being counted twice. It requires successful reload evidence where specified and a recorded absence check for verified removal. The original acceptance thresholds and denominator policy remain unchanged.
- The current integration-enabled suite passed **81 tests**. Three-build regression `evaluation_f7c6b057da` again had zero clean findings, the expected two visibility findings and one ownership finding, with cleanup PASS on all builds. Offline evidence recomputation on the existing readiness pilot reproduced its original clean completion and detection counts in a separate local output. No historical output was replaced. No final or live measurement was launched in this follow-up.
- The [runbook](phase-e-launch-runbook.md) specifies exact preflight, single-slot launch, recovery, audit and scoring commands. The [resource estimate](phase-e-resource-estimate.md) projects about 58 minutes and 256,000 model tokens from the readiness pilot means; a multistep planning scenario is about 2 hours 38 minutes and 987,000 tokens, before deployment resets. The [contributor assignment](phase-e-contributor-assignment.md) lists existing inputs, ownership to assign and required signoffs.

| Readiness | Current state |
| --- | --- |
| Ready to execute | Local draft generation, clean fixed rehearsal, package parity preflight, offline scoring procedure and recovery protocol |
| Blocked by contributor or deployment input | Approved generic task interfaces and jobs, independently authored portal, all private variants and truth, deployed resets and actual runner access isolation |
| Pending final measurement | Sealed 450-slot campaign, separate 27-slot task reference and single-operator comparison, release regression, second-laptop reproduction and final submission |

## Bundled-task generic candidate verification

All five candidates passed through `qa_poc.experiments` in `browser_fixed` mode against the clean bundled app, Chromium and a disposable PostgreSQL schema. No model was called. The previous table is the historical readiness snapshot. Twenty public first-party candidates now have clean generic runner evidence. The five portal cases and deployed evaluator inputs are still open.

- Session replacement `run_ba36a3cb9d00` produced HTTP 200 from the new context and HTTP 401 with `Session expired or revoked` from the old context after the normal sign-out-other-sessions action. The test database contained one surviving session before fixture reset.
- Reload `run_83d20050908b` recorded a successful reload before the title/incomplete assertion. Cross-layer `run_889585bfd6cb` observed the same title and incomplete state in Chromium, the authenticated API and read-only PostgreSQL.
- Ownership `run_a460d70292c2` established that the second signed-in account saw an empty list while the first account's new task existed. Edit/delete `run_37f46cd566d6` verified the changed title in the browser, API and DB, then removed the owned record with conditional DELETE and a confirming HTTP 404. In all four business-record runs the fixture query found the unrelated sentinel and no remaining run-owned row.

The code adds opt-in named-session API access, a run marker on the approved create request, and authenticated cleanup while the owned browser context is open. The app preserves its existing PATCH and DELETE endpoints and adds a POST Save action, visible list state and conditional deletion. The edit/delete objective requires verified removal in the sealed clean score, like booking cleanup. The first focused attempt timed out with local PostgreSQL stopped. A second attempt passed the session assertions and exposed a test assertion using the wrong report field; the complete five-case focused rerun passed after that correction. Historical outputs were kept.

The full integration-enabled regression passed **82 tests**. It repeated all five generic jobs and confirmed HTTP 412 for stale conditional deletion while the unrelated task remained readable. Separately, the three-build reference `evaluation_2d866c0638` retained the expected two visibility findings, one ownership finding and cleanup PASS on every build. Dependency, JavaScript syntax and Git whitespace checks also passed.

Generate the five reviewed development candidates as unapproved job inputs using the [launch runbook](phase-e-launch-runbook.md). The working tree is based on `fec860a` and its current implementation and dependency digest is `5787b26fbf3ab03eae3c3a05f8ec8b0bb58deef411cd4fcc6c3e4f6658b22ddd`. The prior wheel predates these changes and must be rebuilt and verified for a future release seal. The [case review](phase-e-case-review.md) lists the remaining unsupported operations and the [contributor assignment](phase-e-contributor-assignment.md) lists exact private inputs. The final campaign is still unsealed and unrun.

## External public-site rehearsal

The live agent passed SauceDemo login on `run_e597d9127669` and the complete add/reload/remove workflow on `run_6296cc079e97`. Two cart attempts were blocked before their first model action by an initial browser timeout. Both remain in the record. A navigation-specific 12-second read limit enabled the post-fix rerun, with the four-second action/POST and whole-run budgets preserved. Targeted Chromium and scorer regression passed **14 tests**. The restarted cart run recorded 11 linked model calls, 17,522 model tokens, seven HTTP 429s and one HTTP 400. A separate review of stored evidence confirmed reload, persistence and an empty cart after removal.

The updated working-tree implementation and dependency digest is `7c837e24050c6ea52d417672da2cebb794f07d39bbe40f45ad971ec95c461999`. This supersedes the earlier local digest for a future candidate build. Keep the rehearsal separate from the controlled benchmark and its acceptance criteria. See the [public-site report](phase-e-public-site.md) for workflows, sources, exact artifacts and limitations.

## Generic dashboard browser preview

Reviewed browser runs now publish the active Chromium view at observation boundaries and display it through the dashboard's existing local frame endpoint. The preview works in headless mode, identifies the active test session, masks editable fields and retains the last captured view after completion. It follows supported same-origin browser workflows without requiring target-specific code. Browser-only CLI runs and benchmark jobs keep their previous evidence path.

The dashboard/browser regression passed 18 tests. The generic worker test fetched a valid JPEG while the run was waiting for its model response, then fetched the last image after the report had finalized. The authenticated test also published the guest session's view.

## Unified project settings and run workspace

Generic websites and the bundled task application use the same project picker, Project settings and Run workspace. A generic project stores the reviewed request, plan, local credential aliases and optional verification with its model settings and limits. Generic starts require approval tied to the current saved project. Existing task projects keep their previous configuration and start path. The former browser workspace URL opens the unified dashboard.

The generic Live browser panel uses the same viewport and expansion controls as task projects. The worker moves Chromium's pointer to the chosen element and records its location with the masked preview. The dashboard animates the cursor between captured positions and identifies the active browser session. The preview remains observation-based.
