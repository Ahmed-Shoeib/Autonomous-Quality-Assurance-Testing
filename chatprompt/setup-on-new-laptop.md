# Set up on the new laptop

## Transfer both the code and the handoff

Phases A through C and their handoff were published at `f9d0e97f453fe7e34e96d4bbfaf1da40b0e722a2`. Phase D and these handoff updates are local changes at the recorded snapshot. A clone of that published commit needs the patch and untracked archive below unless the Phase D changes have since been published.

[Workspace state](workspace-state.txt) records the new snapshot base and affected files.

Use one of these methods:

- Copy the current repository checkout, including its hidden `.git` directory and all project files listed in the inventory. Exclude `.env`, `.venv/`, `.local/`, `runs/`, Python caches and package build metadata from the default transfer. Keep the same relative layout. Git may see the original detached baseline worktree as missing; it is optional historical evidence.
- Or transfer a patch for tracked changes and a separate archive of the needed untracked files. The following commands create bundles next to the repository. Run them after any final edits so they include the latest handoff.

~~~powershell
# Old laptop, from the original repository root.
git diff --binary HEAD --output=../qa-tracked.patch
$qaUntracked = @(git -c core.quotePath=false ls-files --others --exclude-standard)
$qaUntracked
# Check the printed list against chatprompt/workspace-state.txt before archiving.
[IO.File]::WriteAllLines((Join-Path $PWD '../qa-untracked-paths.txt'), [string[]]$qaUntracked)
tar.exe -cf ../qa-untracked.tar -T ../qa-untracked-paths.txt
tar.exe -tf ../qa-untracked.tar
~~~

Transfer `qa-tracked.patch` and `qa-untracked.tar`, keeping them next to the clone. From a **fresh** destination checkout:

~~~powershell
git clone https://github.com/omarnegm11/Autonomous-Quality-Assurance-Testing.git
Set-Location Autonomous-Quality-Assurance-Testing
git switch -c phase-e-handoff f9d0e97f453fe7e34e96d4bbfaf1da40b0e722a2
git apply --check ../qa-tracked.patch
git apply ../qa-tracked.patch
tar.exe -xf ../qa-untracked.tar
git status --short
~~~

The new branch name isolates the transferred work. No commit is required to resume. Compare the resulting files with the recorded inventory. Review an archive listing before extracting and extract into the fresh intended repository only.

### Optional artifacts

- The copied phase logs and sanitized `evidence-summary.json` are sufficient to resume and contain the important outcomes. Raw `runs/` are ignored and may contain page/request data, preflight inputs, screenshots, source snippets, debug logs, or local absolute paths. Transfer only specific inspected runs if needed, into the matching relative `runs/` paths. The latest raw Phase D live report is `runs/run_a4e91da8f282/`; deterministic fixture artifacts are under `.local/phase-d-final/`. Other key runs are `run_897d76cf1883`, `run_10cc7dadbdd1`, `run_050dc9566c75`, `run_841cbd0b9645` and `evaluation_680f6b8ff0`. Inspection matters even when a report passed secret scans.
- `.local/phase-c-*.json` may contain local test targets, fixture input, approval details or planning traces. If needed, transfer only inspected files. Their servers are old loopback fixtures and must be started anew. Recreate credentials independently.
- The five original course decks and the team's system overview were attachments outside the repo. They are optional for Phase E implementation. If needed, copy the team's files separately and use the lecture mapping in the plan for orientation.

## Phase E development and release setup

Ensure Git is on PATH in the shell that runs the comparison and regression suite. This laptop’s Phase E development checks used Python 3.14.11, Playwright 1.65.2 and PostgreSQL 17.6. Load local credentials using the setup above. Start PostgreSQL and the approved Chromium install before running integration tests.

~~~powershell
$env:QA_INTEGRATION = "1"
python -m pytest -q --tb=short
python -m pip check
python scripts/phase_e_dashboard_smoke.py .local/phase-e-dashboard-transfer-check
~~~

Use a fresh directory for the optional live dashboard command. It uses the configured provider and the local controlled fixtures. Its report identifies verified assertions and actual cleanup. Check the current [Phase E progress](../docs/phase-e-progress.md) for the verified provider settings and known issues.

For final evaluation, install the reviewed wheel under the isolated runner account. Transfer only the sealed public jobs and approved runner access there. The second laptop’s operator should record the release hash, runtime and browser versions, commands, test and run IDs, and any local deviation. Use the [evaluation procedure](../docs/phase-e-benchmark.md) for runner and evaluator setup. Keep private labels, reset controls, holdout code and evaluator credentials in the evaluator environment.
- Regenerate `.local/pgdata`, `.local/pg_admin_password`, `.local/postgres`, `.local/builds`, `.local/browsers`, `.venv` and `.env`. The old portable Git executable lived outside the workspace. Dashboard saved credentials use Windows DPAPI and are tied to the old Windows account. Set up dashboard projects anew. Do not rely on copying encrypted dashboard state.
- Credentials are outside the handoff. Set a Groq credential and any fixture credentials through a private local mechanism. Keep them out of the diff, archive, reports and chat.

## Verified setup path

The package declares Python 3.11 or newer. Windows x64 and Python 3.14 were verified for this working tree. Historical docs also recorded 3.13. Install Git on PATH, Python, and the Playwright browser dependencies. The Windows helper uses a workspace-local PostgreSQL 17.6 cluster (port 55432). On other platforms use an existing local PostgreSQL setup and system Playwright prerequisites. The Windows PostgreSQL setup helper and DPAPI dashboard credential storage were the verified path; cross-platform setup has not been independently validated in this session.

From the transferred repository root, in PowerShell:

~~~powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m pip install -e . --no-deps
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $PWD '.local\browsers'
.\.venv\Scripts\python -m playwright install chromium --no-shell
.\.venv\Scripts\python scripts/local_postgres.py setup
.\.venv\Scripts\python -m pip check
.\.venv\Scripts\python -m qa_poc.cli doctor
~~~

Run the PostgreSQL helper before populating a fresh `.env`. It preserves an existing `.env` and does not add a model key. It creates an application writer, a separate state writer and a SELECT-only verifier using the application DB. For an already provisioned PostgreSQL installation use `README.md` and `.env.example`: create separate application and state databases, configure the verifier with CONNECT and USAGE plus SELECT (including future task tables), and set its default transactions to read-only. No system service is installed by the Windows helper.

### Local environment names

- The bundled application needs `TEST_DATABASE_URL`, `AGENT_STATE_DATABASE_URL`, `VERIFIER_DATABASE_URL`, `TEST_USER_A_PASSWORD` and `TEST_USER_B_PASSWORD`. The helper generates the local values. Leave the three distinct database roles intact.
- For the bundled target use `APP_URL` (default `http://127.0.0.1:8000`) and `APP_SOURCE` (default `.local/builds/clean`). Optional task settings include `API_URL`, `API_SPEC_URL`, `API_AUTH_HEADER`, `API_AUTH_VALUE`, and `WORKFLOW` (`task_lifecycle` or `authentication`).
- For Groq, set `GROQ_API_KEY` in the local process environment or the ignored `.env`. A nonempty `LLM_API_KEY` takes precedence. Use `LLM_PROVIDER=groq`, `LLM_MODEL=qwen/qwen3.8-27b`, `LLM_BASE_URL=https://api.groq.com` (or SDK default) and `LLM_REASONING_EFFORT=none` for the reference profile. These are settings, not secrets.
- The example and measured live runs used `LLM_MAX_RETRY_WAIT_SECONDS=60`, `MAX_SECONDS=600`, `MAX_MODEL_TOKENS=60000` and `MAX_ACTIONS=60`. Default `LLM_RATE_LIMIT_RETRIES=3`. Selected reruns used 6 for their process only. SDK retries were disabled. Studio follow-up passed on `openai/gpt-oss-20b` and the high-level library run on `openai/gpt-oss-120b`, both through Groq with low reasoning effort and six retries. Record any overrides with the resulting run.
- Browser-only use needs the browser, `BROWSERS_PATH` when overriding the default, and a writable `RUNS_DIR`. Reviewed model-driven workflows additionally need local model access. Optional `STOP_FILE` supports cancellation. Authenticated flows accept `--credentials` with a JSON map from plan session names to environment variable names for `username` and `password`; set those variables locally. Keep actual credential values out of workflow requests and plans.
- Keep external tracing disabled with `LANGSMITH_TRACING=false` and `LANGCHAIN_TRACING_V2=false`. No LangChain or LangSmith API key is required.

## Run and verify

~~~powershell
.\.venv\Scripts\python -m pytest -q
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -m pytest -q
Remove-Item Env:QA_INTEGRATION
# Run with the local PostgreSQL cluster started and the application port free.
.\.venv\Scripts\python -m qa_poc.cli evaluate --mode baseline --repeats 1 --headless
~~~

The last integration-enabled suite had 61 passes. It includes the original three-build comparison and uses no hosted model. Expected comparison: clean 9 pass; visibility 7 pass and two expected failures; ownership 8 pass and one expected failure; all cleaned up. The fixed evaluator starts servers itself, so run it with the configured application port free.

For an interactive task deployment run `qa-poc build clean` once per fresh build and then `qa-poc serve`. Use the venv executable or `.\.venv\Scripts\python -m qa_poc.cli` instead of `qa-poc`. In another terminal run `qa-poc run --mode baseline` or `qa-poc run --mode llm --headless`. Start `qa-poc dashboard` for the control panel at loopback port 8080. Run `scripts/local_postgres.py start` to restart a previously prepared local cluster, with the venv Python.

For a controlled browser-only page use `qa-poc observe --url <test-url> --objective "Verify the page title" --expect-title "<title>"`. For a full reviewed browser flow, save a request with `target.url`, `objective.description`, `objective.expected_outcomes`, optional synthetic `objective.test_data`, and approved session/submission settings. Run `qa-poc plan-browser .local/request.json .local/plan.json`, review the result, then use `qa-poc run-browser .local/plan.json --approve`. [Phase C's record](phase-c-progress.md) includes the concrete JSON shape and commands.

Add `--verification .local/verification.json` for optional controlled cross-layer checks. The profile and its local connection references are documented in [Phase D progress](phase-d-progress.md).
