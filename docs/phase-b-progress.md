# Phase B progress

## B1. Shared contracts

`qa_poc/contracts.py` defines target profiles, objectives, ordered test plans, assertion specs, browser observations and evidence references. Plans validate unique assertion IDs and require dependency IDs to appear earlier in the plan. The blackboard registers each plan per run and evaluates dependent assertions only after their prerequisites pass.

**Verified.** The contract tests reject duplicate IDs, unknown dependencies and cycles. The real Chromium catalog test persisted a plan with custom assertion IDs and loaded the same plan back from the file-backed snapshot.

## B2. Target adapters

`qa_poc/task_adapter.py` owns the bundled task application's setup, specialist tools and legacy rule definitions through `task_rules.py`. The existing CLI and dashboard task runs use this adapter. Its preflight and setup establish browser, API, authentication, database and source capabilities. The `qa_poc.tools.ToolLayer` import remains available for existing callers.

`qa_poc/browser_adapter.py` initializes Chromium for ordinary HTTP(S) pages and records which capability is available. The Phase B checkpoint observes the page response, title and bounded visible text. Its CLI uses explicit assertions and does not require a model. Generic navigation strategies, interaction, authentication and other testing tools belong to subsequent phases.

**Verified.** The task reports declare browser, API, authentication, database and source capabilities after successful initialization. The independent library checkpoint declares only browser capability. Both sets of reports include assertion evidence produced by their respective adapters.

## B3. Persistence

The shared runner accepts a file-backed store or the PostgreSQL snapshot mirror used by task runs. Browser-only settings require no task password, database URL or source path. Both paths produce run artifacts under the configured output directory.

**Verified.** The catalog integration invoked the browser-only CLI from a clean working directory without a dotenv file, task credentials, PostgreSQL URLs or source configuration. It also exercised the programmatic browser path with PostgreSQL engine creation guarded by a test failure. The browser observation, shared state, report and cleanup were saved to disk.

## B4. Dynamic assertions and dependencies

Assertions and reporting resolve definitions from the run's registered plan. A missing or failed prerequisite blocks its dependent assertion and the report names the dependency. A failure remains recorded when an assertion is attempted again. Historical report files retain their existing format and fields. The dashboard uses the shared evidence-directory list to include browser-only evidence in the report listing.

**Verified.** In the real catalog test, HTTP 404 failed the response assertion and blocked the dependent content assertion. Unit tests covered unsupported capabilities and preservation of a recorded failure. The current dashboard returned the historical Phase A task report and the Phase B browser report with identical JSON and downloadable Markdown, and listed every assertion evidence reference. The latest three-build reports retain all Phase A report fields.

## Run the browser checkpoint

```powershell
.\.venv\Scripts\python -m qa_poc.cli observe --url http://127.0.0.1:8081/ --objective "Verify the catalog title" --expect-title "Garden supplies"
```

Use the URL and title of a test page you control. The CLI checks for HTTP 200 before checking the title. The programmatic `run_browser_plan` entry point also accepts configured assertion IDs and equality checks against status, title and visible text. Browser evidence, the registered plan, assertion outcomes and cleanup are saved in the run directory.

## Verification

- After the dashboard evidence listing fix, a fresh `QA_INTEGRATION=1` run passed all 49 cases, including the original three-build comparison, dashboard worker and cancellation tests, and the new browser-only integration.
- The new integration exercised custom assertion IDs on a minimal local catalog, round-tripped the plan through the file store, and verified that HTTP 404 records the response assertion as FAIL and the dependent content assertion as BLOCKED. It also launched the CLI from a clean working directory without a dotenv file or task connection variables.
- An independent CLI check against a local library HTML page exited 0. Both browser assertions and cleanup passed in [`run_5a74dd9e088d`](../runs/run_5a74dd9e088d/report.md). The saved observation contains the response status, title and visible text.
- The live Groq authentication regression used `qwen/qwen3.8-27b` and exited 0. Both assertions passed, six model tool calls matched successful execution events, all four specialists participated, the diagnosis review completed and cleanup passed in [`run_2ddfa7d57163`](../runs/run_2ddfa7d57163/report.md).
- `pip check` and `git diff --check` passed. The full test suite emitted 17 LangSmith dependency deprecation warnings on Python 3.14.

### Standalone three-build task comparison rerun

The fixed suite completed with exit 0. The [comparison JSON](../runs/evaluation_680f6b8ff0/comparison.json) records the complete task workflow on all three builds.

| Build | Passed | Failed as expected | Cleanup |
| --- | ---: | --- | --- |
| Clean | 9 | None | PASS |
| Visibility | 7 | `TASK_PERSISTENCE`, `TASK_EDIT` | PASS |
| Ownership | 8 | `OWNER_ONLY_EDIT` | PASS |

All 27 assertion outcomes referenced existing evidence. All builds were source-verified, the three injected findings were reproduced with linked source evidence, and PostgreSQL contained zero run-owned tasks after cleanup.

### Full live task workflow regression

The authentication-only run above covers two checks. A separate full lifecycle run with the default retry setting, [`run_6105dfc237f4`](../runs/run_6105dfc237f4/report.md), passed six assertions and left three blocked after Groq returned `tool_use_failed` and exhausted the configured retries. Cleanup passed. A verification-only rerun used six allowed provider retries while retaining the existing default of three.

The live rerun [`run_897d76cf1883`](../runs/run_897d76cf1883/report.md) used `qwen/qwen3.8-27b` and exited 0 with **9 PASS**, no failed or incomplete assertions, and completed diagnosis. All 20 model tool calls matched execution events across the four specialists. The runner accepted 19 calls and rejected one out-of-order ownership check, then reached that assertion with the required evidence. Every assertion referenced a saved artifact. Cleanup passed, the recorded sessions were revoked or absent, and no run-owned tasks remained in PostgreSQL. The retry allowance applied to this run only.

## Interfaces for the next work packages

- Integration owns run setup, persistence and plan registration.
- Browser tools own observations and later browser actions.
- Agent planning supplies the objective and ordered assertions.
- Verification adapters supply capabilities, assertion results and evidence.
- Evaluation and dashboard work consume the saved report and artifact references.

Phase B has no open checkpoint blocker. The generic entry point currently supports a single browser observation and explicit equality assertions. The bundled task adapter remains the full-stack reference workflow.

See [Phase C progress](phase-c-progress.md) for reviewed browser workflows and live retry settings.
