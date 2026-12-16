# Phase A progress

Reference checkout `4ab0f34d9aaf04039aa9ecec7166ae699474e994`. The original suite was run from the detached worktree at `.local/phase-a-baseline`.

## A1. Local environment

- Created the ignored `.venv` with Windows Python 3.14. Installed the pinned requirements, the editable package and coverage tooling. `pip check` passed.
- Used portable Git on the command PATH for build manifest generation.
- Installed Playwright Chromium 1255 and its runtime tools in `.local/browsers`.
- The setup helper initialized PostgreSQL 17.6 on loopback port 55432 and generated ignored local configuration. `qa-poc doctor` connected to the application, agent-state and verifier databases.

## A2. Baseline

- Original unit and adapter suite produced 27 passes, six integration skips and 36% package statement coverage.
- The original full-suite run produced 32 passes and one failure, with 73% statement coverage. The dashboard authentication worker completed its checks and cleanup but the browser frame endpoint returned HTTP 404. The fixed three-build comparison passed inside that suite.
- The original standalone CLI evaluation also completed with exit 0. Its comparison is `.local/phase-a-baseline/runs/evaluation_c48520f435/comparison.json`. The clean build produced nine passing checks. The visibility build failed `TASK_PERSISTENCE` and `TASK_EDIT`. The ownership build failed `OWNER_ONLY_EDIT`. All three fixed runs reported successful cleanup.

## A3. Stabilization

- CLI runs and dashboard validation share source/deployment, API and verifier preflight. A version mismatch blocks execution before browser launch or login.
- The authentication workflow has an execution-time tool allowlist. Browser form validation reports the browser's actual message.
- State database initialization failures produce blocked reports when the local artifact directory is writable. Cleanup reports retain session revocation outcomes and distinguish missing cleanup work from successful cleanup.
- The CLI returns 0 for passing runs, 1 for completed runs with application failures and 2 for blocked or incomplete runs. The comparative evaluator continues to record seeded failures as evaluation results.
- The dashboard publishes an initial masked JPEG from the actual browser page while Chromium starts its screencast.
- Groq credentials can come from `GROQ_API_KEY` in the process environment or ignored `.env`. An explicit `LLM_API_KEY` takes precedence. The Groq fallback applies only to Groq projects.
- Regression coverage includes deployment mismatch, authorization at tool dispatch, state-store failure, outcome exit codes, cleanup status and Groq credential selection.

## Verification after stabilization

- With `QA_INTEGRATION=1`, the full suite passed all 43 cases, including the six real Chromium and PostgreSQL integrations. Package statement coverage was 73% in the coverage process.
- The updated standalone CLI evaluation exited 0 and reproduced the original three-build outcome matrix with cleanup PASS on every build. The saved comparison is `runs/evaluation_d33bd1f2e0/comparison.json`.
- The suite exercised dashboard start, stop, browser frame delivery, Chromium recovery, session checks, run-owned data cleanup and the three-build comparison. The Groq adapter tests used mocked provider HTTP.
- `pip check` and `git diff --check` passed. LangSmith emitted 17 dependency deprecation warnings on Python 3.14.

## Live Groq verification

- The saved local credential was available. The clean source-matched task deployment used the configured Groq model `qwen/qwen3.8-27b`.
- First live attempt `run_6b2f95e1b407` passed six assertions, marked three blocked and reported cleanup PASS. The runner recovered from several HTTP 429 responses before a Groq HTTP 400 terminated the run. Groq accepted a reconstructed copy of the final request on a separate diagnostic call. The original HTTP 400 subtype was unavailable in the saved trace.
- The retry handler now records provider status without the response body. Groq HTTP 400 responses explicitly marked `tool_use_failed` are eligible for a bounded model-call retry. Other HTTP 400 responses still stop the run. Nine targeted rate-limit and Groq adapter tests passed.

- The full task workflow rerun, [`run_967c1951cbd6`](../runs/run_967c1951cbd6/report.md), exited 0 with **9 PASS**, zero failures or incomplete checks, and a completed diagnosis review. All 17 live Groq tool-call IDs matched successful execution events across the four specialists. Groq reported 32,275 model tokens across successful responses. The rerun recovered from 17 HTTP 429 responses and four HTTP 400 tool-generation rejections.
- Every assertion referenced existing evidence. The run saved two screenshots, eleven API artifacts, five database artifacts and one diagnosis evidence artifact. No run-owned records remained in PostgreSQL, all four HTTP and browser session cleanup entries were verified as revoked or absent, and the credential was absent from the text artifacts scanned.
- After the retry change, the unit and adapter suite passed 38 cases with six opt-in integration cases skipped. The live run exercised Chromium, PostgreSQL and the real provider together. Phase A live verification is complete.

See [Phase B progress](phase-b-progress.md) for the architecture changes and verification.
