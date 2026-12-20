# Revised evaluation release runbook

Use the [scope decision](../chatprompt/evaluation-scope-decision.md) for cohort sizes and acceptance thresholds. This runbook supersedes the old launch commands for the new release. Preserve the [original runbook](phase-e-launch-runbook.md) and its historical artifacts.

## 1. Prepare and review candidates

```powershell
.\.venv\Scripts\python -B -m scripts.public_evaluation_drafts .local/review-public
.\.venv\Scripts\python -B -m scripts.phase_e_public_drafts --upgrade-coverage --tasks-url $TaskURL --library-url $LibraryURL --shopping-url $ShoppingURL --booking-url $BookingURL --booking-profile $BookingProfile .local/review-controlled
```

Each approved case template has a `launch` object and a `fixed` or `fixed_review_only` list. Keep the templates in `approved/controlled/<case>.json` and `approved/public/<case>.json`. All drafts start unapproved. Review observable outcomes, controls, dependencies, fixture resets and per-mode parity before setting approval. Deep controlled checks must map to the appropriate requirement. Review the generators' suggested mappings against the actual objectives.

For public preflight, configure the documented synthetic student and demonstration password under `QA_BROWSER_PRACTICE_USERNAME` and `QA_BROWSER_PRACTICE_PASSWORD`. Place the documented deliberately invalid values under `QA_BROWSER_PRACTICE_WRONG_USERNAME` and `QA_BROWSER_PRACTICE_WRONG_PASSWORD`. Keep values out of the templates and artifacts. Reconfirm the dataset order and permitted request cadence and test the five public plans through the normal agent pathway as individually named development rehearsals before approving the sealed cohort. Use fresh contexts. [Documented login cases](https://practicetestautomation.com/practice-test-login/). [Documented table behavior](https://practicetestautomation.com/practice-test-table/).

## 2. Evaluator-only preparation

Use an evaluator filesystem denied to the real runner identity. Set workspace-specific paths locally. The next commands package data and make no target or provider calls.

```powershell
.\.venv\Scripts\python -B -m qa_poc.evaluation_release schedule docs/phase-e-matrix.json "$Evaluator/schedule.json"
.\.venv\Scripts\python -B -m qa_poc.evaluation_release stage docs/phase-e-matrix.json "$Evaluator/schedule.json" $Approved $Runner
.\.venv\Scripts\python -B -m qa_poc.evaluation_release check docs/phase-e-matrix.json $Runner $Evaluator
```

- The evaluator supplies `truth.json` covering every assertion, including independently observed signatures for seeded failures and proof of required reload and cleanup. The private schedule must be generated once and kept outside the runner's deployment and artifacts.
- The evaluator supplies `review.json` using the schema in [evaluation_release.py](../qa_poc/evaluation_release.py). Digest fields bind exact JSON receipts under `receipts/`. Each controlled target needs `<target>-fixture.json`, `<target>-clean-reset.json`, and `<target>-seeded-reset.json`. The other receipts are `runner-access.json`, `public-preflight.json`, `second-laptop.json`, and `scoring-review.json`. Record real review, settings and deployment receipts with their accountable owner and timestamp. Run negative access checks under the actual runner identity for evaluator storage, truth, signatures, pairing and seeded source. Check the runner can read approved jobs and write only its own run artifacts.
- Time the real reset protocol, confirm provider capacity and pricing revision, and record final locale/Chromium, reviewed seed and budgets. The dry check validates shapes, file digests, coverage and pairing. Human deployment and access checks require actual receipts.

## 3. Seal and execute only after gate approval

Once the evaluator has verified every required gate, the dry-run command must pass. The mechanics below are the release procedure and have not been run against any real campaign package.

```powershell
.\.venv\Scripts\python -B -m qa_poc.evaluation_release seal docs/phase-e-matrix.json $Runner $Evaluator
.\.venv\Scripts\python -B -m qa_poc.experiments run "$Runner/$Cohort/jobs/$TrialId.json" "$Attempts/$TrialId.json" --seal "$Runner/$Cohort/seal.json"
.\.venv\Scripts\python -B -m qa_poc.experiments score "$Evaluator/$Cohort/truth.json" $Attempts $Runs $NewScoreFile --seal "$Runner/$Cohort/seal.json"
.\.venv\Scripts\python -B -m qa_poc.evaluation_release compare docs/phase-e-matrix.json "$Evaluator/schedule.json" $ControlledScores $SingleScores $NewComparisonFile
```

`$Cohort` is `controlled`, `public` or `single`. Run serially after the evaluator verifies the intended reset. Every slot has a distinct run directory and one canonical attempt record. Preserve all failed or blocked attempts. If a development retry is necessary, use a new attempt path and keep it outside the frozen score inputs. For a crash before a report exists, preserve the original manifest and classify the slot from its evidence. A changed executable, job or approved configuration needs a new release package. The evaluator-only compare command joins the prespecified pairs and preserves blocked and missing outcomes. Score public evidence as a separate generalization cohort and report provider or site blocks in its own denominator.

## Planning estimate

The three cohorts have 135 fixed, 135 random and 183 live executions. Applying [measured pilot means](phase-e-resource-estimate.md) of 4.23 seconds fixed, 14.06 random, and 4.91 live gives about **56 minutes and 313,000 model tokens**. At 45 seconds per live run and the successful dashboard mean of 6,579 tokens, plan for **about 3 hours and 1.20 million tokens**. At 90 seconds and 7,829 tokens, plan for **about 5 hours 16 minutes and 1.43 million tokens**. Each estimate excludes fixture reset time, provider availability gaps, reviews, recovery and the separate reference. Add measured deployment reset time for the 408 controlled and comparison runs. The one-call diagnosis smoke is functional evidence and does not estimate overall model usage.
