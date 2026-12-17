# Phase C progress

## Implementation and verification

| Task | Implementation and verified behavior |
| --- | --- |
| C1 | The functional browser observes roles, labels, visible text, filled and disabled states, selection and toggles. Each observation gets fresh control references. Both fixtures exposed their controls without engine-specific selectors. The live reservation showed filled state without retaining field values. |
| C2 | Approved actions cover the start page, links and buttons, fill, option selection, toggles, submit, reload and condition-based waits. Live library execution clicked a link, filled a field, selected a branch, enabled a checkbox and submitted the form. Deterministic tests covered reload and delayed content. |
| C3 | `plan-browser` drafts a typed plan from the plain-language objective and supplied expected outcomes. `run-browser --approve` runs the reviewed file. Groq generated the library and Studio drafts. Review corrected the Studio draft to use an explicit submit action for its JavaScript button. |
| C4 | The scheduler uses dependencies and capabilities to select browser or authentication work. A deterministic verifier judges captured observations. The native fixture demonstrated a failed assertion blocking its dependent assertion. |
| C5 | Named sessions use separate browser contexts. Credential aliases are filled locally. Deterministic Chromium tests passed both native and JavaScript login flows, with authenticated member and signed-out guest checks. The Studio live attempt submitted once and hit an HTTP 429 before assertions could finish. |
| C6 | The runner replans individual actions from fresh observations and feedback within each reviewed step. Tests covered a replaced DOM node, repeated observations, cancellation and lost confirmation after a committed submission. The uncertain submission was sent once. |

Workflow actions are scoped to a controlled target's origin, and explicit submission authorizes at most one POST for the action. The generic workflow is driven through the CLI. Generic API and database verification, source diagnosis and reusable replay remain later work.

## Plan and run

Save this shape to an ignored local request file, using a controlled site and synthetic data.

~~~json
{
  "target": {"url": "http://127.0.0.1:8081/"},
  "objective": {
    "description": "Select the North branch and submit a test reservation",
    "expected_outcomes": ["Reservation placed"],
    "test_data": {"reader": "Fixture Reader", "branch": "North"}
  },
  "sessions": ["default"],
  "allow_submit": true
}
~~~

~~~powershell
.\.venv\Scripts\python -m qa_poc.cli plan-browser .local/request.json .local/plan.json
# Review the target, expectations, data aliases, steps and allowed actions.
.\.venv\Scripts\python -m qa_poc.cli run-browser .local/plan.json --approve
~~~

For an authenticated workflow, pass `--credentials .local/credential-refs.json` with mappings such as `{"member":{"username":"QA_FIXTURE_USER","password":"QA_FIXTURE_PASSWORD"}}`. Set the two environment variables for the test account. Keep credentials out of request and plan files. Configure `STOP_FILE` for cooperative cancellation.

## Live verification

All entries used Groq `qwen/qwen3.8-27b`, a 60-second maximum retry delay, a 600-second run budget and zero SDK retries. Application-level retry allowances are listed below.

| Run | Allowed provider retries | Observed result |
| --- | ---: | --- |
| [Phase A first full lifecycle](../runs/run_6b2f95e1b407/report.md) | 3 | Six passed, three blocked after HTTP 400, cleanup passed. |
| [Phase A full lifecycle rerun](../runs/run_967c1951cbd6/report.md) | 3 | Nine passed, cleanup passed. |
| [Phase B authentication](../runs/run_2ddfa7d57163/report.md) | 3 | Two passed, cleanup passed. |
| [Phase B default-retry full lifecycle](../runs/run_6105dfc237f4/report.md) | 3 | Six passed, three blocked after tool-generation retries ran out, cleanup passed. |
| [Phase B full lifecycle rerun](../runs/run_897d76cf1883/report.md) | 6 | Nine passed, cleanup passed. |
| [Phase C library draft](../.local/phase-c-live-plan.json.trace.json) | 6 | One parsed model response produced the reservation plan that was approved for execution. |
| [Phase C library first execution](../runs/run_d915750e0d68/report.md) | 6 | Missing filled-state feedback led to repeated fills. The no-progress bound stopped the run. No reservation POST was sent, and cleanup passed. |
| [Phase C library rerun](../runs/run_5407e453cc23/report.md) | 6 | One assertion passed and six live tool calls matched successful execution events. The server recorded exactly one reservation POST. Confirmation evidence and cleanup passed. |
| [Phase C Studio draft](../.local/phase-c-studio-plan.json.trace.json) | 6 | The draft preserved the expected outcomes and prerequisite. Review changed the JavaScript login step to permit explicit submission. |
| [Phase C Studio execution](../runs/run_841cbd0b9645/report.md) | 6 | The JavaScript form received one login POST. A terminal HTTP 429 blocked verification of both assertions. Cleanup passed. |

## Regression and reporting

New fixed, random and scripted run reports mark intentional non-LLM execution as `NOT_REQUESTED`. New fixed and random comparisons use the same marker. Historical files retain their recorded outputs, including the failed Phase B default-retry run.

The final `QA_INTEGRATION=1` suite passed all **54 tests**, including the existing task three-build comparison, the Phase B checkpoint, and five Phase C Chromium cases. The suite emitted 17 dependency deprecation warnings. `pip check` and `git diff --check` passed. I matched every logged model tool-call ID to its execution event for the three browser live attempts and verified that the configured provider key was absent from their text artifacts.

The original Phase C checkpoint passed on the library fixture. Native and JavaScript authentication, credential isolation, assertion failure, dependency blocking and recovery also have deterministic Chromium evidence.

## Verification follow-up

### Studio and high-level library objective

- **Studio.** The live [authentication rerun](../runs/run_10cc7dadbdd1/report.md) passed both `member_login` and `guest_state`. The model executed eight traced calls across the two browser contexts. The member reached the authenticated dashboard and the guest observed `Signed out`. The fixture recorded one login POST. Both contexts closed. Server-side session revocation was not verified, and the application's server-side cleanup is unresolved.
- **Library.** The request supplied the objective "Reserve a book at the North branch with reminders enabled and verify confirmation." The expected outcome `Reservation placed` and inputs for `reader` and `branch` were separate. No control names or click-by-click instructions were supplied. The [generated draft](../.local/phase-c-high-level-plan.json) grouped the workflow into one confirmation assertion with navigation, fill, select, toggle and submit permissions. During review I added only `click` to permit following the reservation link. The [reviewed plan](../.local/phase-c-high-level-reviewed.json) kept the original objective, inputs and assertion.
- The [live library execution](../runs/run_050dc9566c75/report.md) passed the confirmation with nine traced model calls and closed its browser context. The [fixture verification](../runs/run_050dc9566c75/fixture_verification.json) confirmed one reservation POST with the requested branch and reminder and one record intentionally retained in memory until teardown. The runner issued no removal, and the report records removal as unverified.

### Provider and execution attempts

These follow-ups retained six allowed application-level retries, a 60-second wait cap, a 600-second run limit, a 60,000-token limit and zero SDK retries. GPT-OSS attempts used low reasoning effort. The alternate model selections applied only to these commands.

| Attempt | Groq model | Result |
| --- | --- | --- |
| [Studio quota recheck](../runs/run_630c3569fdca/report.md) | `qwen/qwen3.8-27b` | HTTP 429 requested 864.25 seconds, above the 60-second cap. No login request was sent. |
| [Studio alternate first attempt](../runs/run_93e053eee6dd/report.md) | `openai/gpt-oss-20b` | Repeated fills tripped no-progress detection. No login request was sent. |
| [Studio alternate second attempt](../runs/run_a26685775ac6/report.md) | `openai/gpt-oss-20b` | One login POST returned the expected page state, but rejected follow-up actions prevented recording it. The runner stopped with no progress. |
| [Studio final live run](../runs/run_10cc7dadbdd1/report.md) | `openai/gpt-oss-20b` | Both assertions passed. |
| High-level library first draft | `openai/gpt-oss-20b` | The validator rejected a draft with a missing check action. No browser ran. |
| [High-level library accepted draft](../.local/phase-c-high-level-plan.json.trace.json) | `openai/gpt-oss-120b` | Validated one confirmation assertion. Reviewed with one added action permission. |
| [High-level library first execution](../runs/run_7f6f8674dbf3/report.md) | `openai/gpt-oss-120b` | Browser timed out before the first observation or model action. No submission was authorized. |
| [High-level library final live run](../runs/run_050dc9566c75/report.md) | `openai/gpt-oss-120b` | Confirmation passed. One tool-generation rejection was retried within the existing allowance. |

The original [Studio quota-blocked attempt](../runs/run_841cbd0b9645/report.md) remains in the record. The follow-up fixes reject an already-applied fill without exposing its value and let the deterministic verifier record an observed match after a rejected or stalled follow-up. The report separately records browser closure, server session revocation evidence, authorized POST attempts and application-data disposition.

The follow-up `QA_INTEGRATION=1` suite passed all 54 cases. The Chromium tests verified separate cleanup fields, retention policy, unresolved submission handling, repeated fill rejection and deterministic verification after a rejected follow-up. `pip check` and `git diff --check` passed.

## Closeout

**Phase C is complete.** The successful Studio and high-level library reports are the live checkpoint evidence. Both reports were rechecked against their saved JSON and assertion evidence files. The previous integration-enabled run passed all 54 tests after the reporting change, including cleanup disposition, uncertain submissions, repeated-fill rejection and verification after a rejected follow-up. The closeout did not rerun the suite.

- Studio closed both browser contexts. Server-side session revocation remains unverified and application-data status remains unresolved. The login POST established authentication session state. It provides no evidence that a business record was created or needs deletion.
- The library fixture confirmed that one reservation was intentionally retained in memory until fixture teardown. Browser closure and reservation disposition are recorded separately.
- Generic API and database verification, reusable replay, source-supported diagnosis and application-data reconciliation are outside the Phase C closeout. The earlier failed and blocked attempts remain linked above.

See [Phase D progress](phase-d-progress.md) for later cross-layer verification and cleanup.
