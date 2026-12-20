# Phase E case and reset review

> The independently prepared portal cases below are historical. The [approved scope decision](../chatprompt/evaluation-scope-decision.md) keeps the 20 controlled objectives and introduces a separate public cohort.

The final matrix has 25 objectives. Twenty have public job candidates exercised through the generic fixed runner against clean first-party fixtures. The five independent-portal objectives still need contributor-authored jobs. All candidates require approval against the actual deployed origin, reset state and private evaluator inputs. The legacy task reference and historical pilot remain separate cohorts.

| Case | Generic runner evidence or candidate | Final review and reset check |
| --- | --- | --- |
| tasks-session-revocation | Five assertions in `run_ba36a3cb9d00`. The old and replacement contexts both signed in. The replacement session used the ordinary **Sign out other sessions** control. Authenticated API reads then returned 200 for the replacement and 401 with `Session expired or revoked` for the old context. The fixture database retained one session. | Reset sessions and tasks for the synthetic account before starting. The expected replacement task list is empty. The old context remains open until the API check and teardown. |
| tasks-reload-created | `run_83d20050908b` created the reviewed incomplete task and saw its title and state after a trace-backed reload. | Start without a task from this trial. Keep the post-reload check tied to `reloaded`. |
| tasks-cross-layer | `run_889585bfd6cb` observed the title and incomplete state in Chromium. The authenticated API and read-only PostgreSQL matched the title and Boolean `false`. | Configure the read-only verifier and the deployed task schema. Keep the task lookup scoped to the synthetic account and run marker. |
| tasks-ownership | `run_a460d70292c2` created a task in the owner context and observed the other account's empty list after readiness in a separate signed-in context. | Reset the second account to an empty list. The case checks UI list isolation with ordinary sign-in. |
| tasks-edit-delete | `run_37f46cd566d6` edited the owned task through the app's Save control, checked the new value in the UI, API and DB, and removed it through configured conditional cleanup. DELETE returned 204, a fresh read returned 404, and PostgreSQL still contained the unrelated sentinel. | Require verified removal in the clean oracle. Keep the same conditional endpoint and unrelated sentinel in the deployed reset. |
| library-reservation-form | Draft and fixed clean fixture | Start at home, check the reservation route and heading. Verify the same navigation in both states. |
| library-branch-choice | Draft and fixed clean fixture | Empty reservations, one authorized form submission, verify North after the confirmation route. |
| library-reminder | Draft and fixed clean fixture | Empty reservations, initial reminder off, verify submitted preference. Do not carry reservations forward. |
| library-required-name | Draft and fixed clean fixture | Leave reader empty. Require the terminal validation notice and independently check that the fixture received no reservation. |
| library-session-isolation | Draft and fixed clean fixture | Use separate fresh browser contexts. Set the synthetic member aliases and verify signed-out guest state. Reset application state; report server-side revocation separately if configured. |
| shopping-filtered | Draft and fixed clean fixture | Start with unchanged catalog and empty cart/context. Gate on terminal status independent of the filter outcome. |
| shopping-sort | Draft and fixed clean fixture | Confirm the known unsorted input, then verify ordered results under the common timing profile. |
| shopping-add | Draft and fixed clean fixture | Empty local storage; assert the notebook is present at quantity one. |
| shopping-quantity | Draft and fixed clean fixture | Empty cart, apply the reviewed notebook/quantity operations and assert quantity two. |
| shopping-reload | Draft and fixed clean fixture | Use the same context for set, reload and check. Record the reload step in private truth so the persisted text cannot pass without a successful reload event. |
| booking-choose-date | Draft and fixed clean fixture | Start from the reviewed defaults. The clean draft changes date first because the current default equals the required date. |
| booking-invalid-date | Draft and fixed clean fixture | Use the reviewed earlier date, run the availability check and observe the terminal validation outcome. Select a private variant with distinguishable readiness and failure evidence before sealing. |
| booking-delayed-availability | Draft and fixed clean fixture | Agree on an equivalent delay and check the non-busy terminal result. Record clock and delay settings. |
| booking-review | Draft and fixed clean fixture | Start with an unsubmitted form. Confirm the review value and verify only the review operation ran. |
| booking-cross-layer-cleanup | Draft and fixed clean fixture with API/DB | Use a fresh namespace, same table/route bindings and unrelated sentinel. Require UI, API and DB agreement and recorded verified removal. Evaluator separately checks no owned row remains and the sentinel survived. |
| portal-signin | Public objective | Independent contributor supplies a fresh session and approved account alias. |
| portal-read-profile | Public objective | Independent contributor supplies the initial synthetic profile, session state and expected visible field. |
| portal-edit-profile | Public objective | Independent contributor resets the original field value and reviews a safe edit and reload check. |
| portal-cross-layer | Public objective | Independent contributor supplies equivalent UI, API and storage fields with approved read-only verifier access. |
| portal-guest-isolation | Public objective | Independent contributor demonstrates isolated starts and a guest observation after an authenticated workflow. |

For each target, the evaluator reproduces the clean start and a seeded start before sealing, runs the reset twice, and compares a recorded starting-state fingerprint after each reset. Include fixture digest, schema, relevant rows or browser storage, account/session state, synthetic data, stable origin, readiness markers and timing. Run serially whenever a deployment or state store is shared. The first-party development servers use fresh in-memory state, browser contexts or isolated PostgreSQL tables. Equivalent deployed resets remain to be exercised.

The bundled-task candidates use a clean build of the real bundled server, a disposable PostgreSQL schema and Chromium. The public draft generator emits candidates with the approval flag unset; the integration rehearsal approved them only for the disposable deployment. Its JSON reports record `browser_fixed` and `NOT_REQUESTED` for provider execution. No legacy adapter was used for these five checks. The [contributor assignment](phase-e-contributor-assignment.md) and [runbook](phase-e-launch-runbook.md) cover the independent inputs still needed for final measurement.

The generic browser still authorizes one same-origin POST per approved submit action. The application provides a POST-backed Save action and keeps its existing PATCH API. Deletion in this job is the reviewed, run-owned conditional cleanup operation. Arbitrary browser PATCH/DELETE, authentication replay across fresh contexts and revocation of every session at teardown are outside this evidence. Earlier Studio revocation remains unverified. Its browser shutdown was a separate outcome.

To rerun the local acceptance, start the configured test PostgreSQL instance and use the repository's Chromium installation. The test creates and removes its own schema.

~~~powershell
$env:QA_INTEGRATION = "1"
python -m pytest -q tests/test_phase_e_tasks.py
~~~

The deployed drafts use `QA_BROWSER_TASK_A_USER`, `QA_BROWSER_TASK_A_PASSWORD`, `QA_BROWSER_TASK_B_USER`, `QA_BROWSER_TASK_B_PASSWORD` and `QA_VERIFIER_TASK_DB_URL`. Provision these through the runner's credential mechanism. The A aliases serve the old and replacement contexts independently. Apply the reviewed task schema to the database checks and grant the verifier read-only access.
