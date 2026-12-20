# Phase E final evaluation runbook

> Historical launch procedure for the original 450-slot seal. Do not use it to launch the revised campaign. See the [approved scope and prerequisites](../chatprompt/evaluation-scope-decision.md). The replacement seal and launch procedure are future integration work.

**Current gate: hold launch.** Final jobs, reviewed private truth, independent portal and deployed isolation evidence are outstanding. This runbook is executable once the evaluator signs off those inputs. Existing pilot and regression outputs are history and stay in their original paths.

## 1. Prepare a new release namespace

On the evaluator machine, set the following variables to the actual disjoint roots. The public package is read-only for the runner after publication. Give the runner a separate writable artifact root. Install the exact candidate wheel on the runner with its dependencies and the recorded Chromium. Load secrets only for the required accounts, provider and optional read-only verifier.

~~~powershell
$EvalRoot = $env:QA_EVAL_PRIVATE_ROOT
$Package = $env:QA_EVAL_PUBLIC_PACKAGE
$Artifacts = $env:QA_EVAL_ARTIFACT_ROOT
$Matrix = (Resolve-Path docs/phase-e-matrix.json).Path
python -m qa_poc.evaluation_freeze schedule $Matrix (Join-Path $EvalRoot schedule.json)
~~~

The schedule is private and creates 450 opaque IDs in a new file. Preserve it when assigning cases. The evaluator prepares `review.json` from the `trial`, `case`, `variant` and `repeat` columns, leaving the mode in the private pairing sheet and per-trial truth/job. Prepare `truth.json` with a verdict for each approved check, independently observed signatures, the reviewed reload step where required, and verified removal for clean booking cleanup and task edit/delete. Publish only reviewed `jobs/<opaque-id>.json` files. The allowlist for each public package contains the approved jobs and final seal; expose fixed scripts only in fixed jobs. The evaluator confirms the same launch, timing and starting data across all arms and records the exact reset and restore commands privately. Preserve the seeded random values from the review and never reroll them after a result.

The optional first-party draft command writes 20 unapproved authoring files to a new evaluator folder. Use synthetic fixtures and a sanitized booking verification profile. The five portal cases come from the independent contributor. The bundled task drafts can be generated alone by passing only the task URL and output directory. For a non-default deployment schema, also pass `--task-schema`.

~~~powershell
python scripts/phase_e_public_drafts.py --matrix $Matrix --tasks-url $env:QA_EVAL_TASKS_URL --library-url $env:QA_EVAL_LIBRARY_URL --shopping-url $env:QA_EVAL_SHOPPING_URL --booking-url $env:QA_EVAL_BOOKING_URL --booking-profile (Join-Path $EvalRoot booking-public-profile.json) (Join-Path $EvalRoot first-party-drafts)
~~~

## 2. Validate without execution, then seal

Check the per-case review and signoffs, prove deployed access isolation under the actual runner identity, verify clean and seeded start fingerprints from repeated deployed resets, and review release hashes, settings, rate revision and the mode schedule. A successful Python check confirms package consistency and the private canary exclusion. Deployment and ownership proof come from the reviewers. Only after those checks pass should the evaluator run the second command.

~~~powershell
python -m qa_poc.evaluation_freeze seal $Matrix $Package $EvalRoot --check
python -m qa_poc.evaluation_freeze seal $Matrix $Package $EvalRoot
~~~

## 3. Execute a released slot

The evaluator selects one prespecified slot and applies its private reset, then checks the starting-state fingerprint and releases only the opaque ID to the runner. Collect a deployment/reset receipt on the evaluator side. Run paired arms serially on shared fixtures, with a fresh browser context and equivalent target state each time. The following command runs **one** released slot under the runner account. There is intentionally no unconditional loop that can bypass the reset gate.

~~~powershell
$Package = $env:QA_EVAL_PUBLIC_PACKAGE
$Artifacts = $env:QA_EVAL_ARTIFACT_ROOT
$env:RUNS_DIR = Join-Path $Artifacts runs
$Trial = $env:QA_RELEASED_TRIAL
if ($Trial -notmatch '^[a-f0-9]{24}$') { throw 'Provide a released opaque trial ID' }
New-Item -ItemType Directory -Force (Join-Path $Artifacts attempts), (Join-Path $Artifacts logs) | Out-Null
$Attempt = Join-Path $Artifacts "attempts/$Trial.json"
$Log = Join-Path $Artifacts "logs/$Trial.log"
if ((Test-Path $Attempt) -or (Test-Path $Log)) { throw 'Trial already attempted' }
python -m qa_poc.experiments run (Join-Path $Package "jobs/$Trial.json") $Attempt --seal (Join-Path $Package seal.json) *> $Log
$ExitCode = $LASTEXITCODE
if ($ExitCode -ne 0) { Write-Warning "Runner stopped with exit code $ExitCode. Preserve the attempt and log." }
~~~

If reset fails before launch, keep the planned slot and record its blocked status. For reset failures only, the evaluator can create a scoring-side manifest containing the opaque `trial`, sealed `mode` and `status` set to `BLOCKED_RESET`. Keep the private reset error separately. For a runner interruption, leave its existing attempt and log intact. If the job never wrote a manifest, retain the log and count the missing slot. If a submission or cleanup is uncertain, stop release of the next shared slot, reconcile the run-owned record using the evaluator oracle and reset the fixture before continuing. Do not resubmit the same job. Continue with the next released ID. Any diagnostic rerun belongs in a separate namespace and stays out of the original score.

Use this only on the evaluator side after confirming the slot never launched. Set `QA_BLOCKED_TRIAL` to the reset-blocked opaque ID.

~~~powershell
$Trial = $env:QA_BLOCKED_TRIAL
if ($Trial -notmatch '^[a-f0-9]{24}$') { throw 'Provide a scheduled opaque trial ID' }
$Schedule = Get-Content (Join-Path $EvalRoot schedule.json) -Raw | ConvertFrom-Json
$Slot = @($Schedule | Where-Object { $_.trial -eq $Trial })
if ($Slot.Count -ne 1) { throw 'Expected one matching scheduled slot' }
$AttemptDir = Join-Path $Artifacts attempts
New-Item -ItemType Directory -Force $AttemptDir | Out-Null
$Attempt = Join-Path $AttemptDir "$Trial.json"
if ((Test-Path $Attempt) -or (Test-Path (Join-Path $Artifacts "logs/$Trial.log"))) { throw 'Preserve the existing attempt' }
@{ trial = $Trial; mode = $Slot[0].mode; status = 'BLOCKED_RESET' } | ConvertTo-Json | Set-Content -Encoding utf8 -LiteralPath $Attempt
~~~

When a package or environment drifts, stop before the next slot, retain package hashes, logs and manifests, restore the sealed configuration and continue unstarted slots only after reviewing the impact. Material changes to code, dependencies, scoring, jobs, timing, resets, provider settings or scope require a fresh cohort and seal. Retain prior attempts. An approval or setup error cannot be silently recoded as a detected defect.

## 4. Audit and score offline

On the evaluator machine, audit the public package and the independently mounted artifact tree. Hash or snapshot outputs before scoring. Use a distinct output filename whenever producing a new analysis. Audit and score from the packaged candidate version and verified receipts.

~~~powershell
python -m qa_poc.evaluation_freeze audit $Package $EvalRoot
python -m qa_poc.evaluation_freeze audit $Artifacts $EvalRoot
python -m qa_poc.experiments score (Join-Path $EvalRoot truth.json) (Join-Path $Artifacts attempts) (Join-Path $Artifacts runs) (Join-Path $EvalRoot score.json) --seal (Join-Path $Package seal.json)
~~~

Join scored rows to the private schedule by opaque ID for per-case repetition and paired comparisons. Preserve raw counts and denominators. Review trace-backed reloads, owned and unrelated data after cleanup, session revocation evidence, replay eligibility and source claims separately. Keep supported blocked trials in their denominator. Measure 85% overall clean completion, 75% per target, 80% seeded recall and 90% precision under the agreed scoring rules. Run the [separate 27-slot task reference and single-operator comparison](phase-e-benchmark.md#separate-task-reference-and-single-operator-comparison) only after approving their settings and fresh task state. Their results do not fill generic slots.
