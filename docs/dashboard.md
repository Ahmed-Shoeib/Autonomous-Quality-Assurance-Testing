# QA Studio dashboard

From the repository folder:

```powershell
.\.venv\Scripts\python -m qa_poc.cli dashboard
```

Open **http://127.0.0.1:8080**. Use `--port 8081` to select another port. Start local test applications separately. The bundled task deployment also requires PostgreSQL.

## Start a project

In **Project settings**, select **Generic website** for a browser workflow or **Bundled task application** for the prepared test deployment. Use **Save and start** to save new or edited settings and launch the run. You can also select **Save project** on its own and start later. If you select **Start run** in the workspace with unsaved settings, the dashboard opens Project settings.

For a generic website, enter its URL, objective, expected outcomes, and any optional test data. Draft a plan or paste a reviewed one, then check **I reviewed this plan and connection settings**. Editing the settings clears the approval, so check it again before starting. For workflows that sign in, add the test account's environment variable names under **Test data and connections**. The dashboard can read account aliases from its environment or from the repository's ignored `.env` file.

To verify the website's API as part of the run, open **Project settings → API endpoint checks** and select **Add API endpoint**. Enter a same-site path such as `/api/health` and the expected HTTP status. To verify a JSON field too, enter its expected JSON value and use a field path such as `["service", "state"]`. Leave the expected value blank for a status-only check. For a login-protected endpoint, enter the browser session and the login check ID under **Response field and dependencies**. The connection settings also accept an optional OpenAPI path or bearer-token environment variable reference. Results from these read-only GET checks appear under **API Explorer** and in the saved report.

## Configure the bundled task application

1. Choose **Project settings** and enter the website URL, matching prepared source folder, optional repository reference, and expected deployment version or commit.
2. Configure the two test identities and roles, API base URL and OpenAPI specification, optional API authentication header, separate application and shared-state databases, and read-only verifier connection.
3. Enter requirements and choose **Task lifecycle & access control** or **Authentication & sessions**. Choose **Autonomous agents** for real model-selected actions. The fixed and random modes are explicitly labelled baselines.
4. Choose the installed model provider (Groq or OpenAI), model ID, optional endpoint/reasoning setting, and credentials. Blank credential inputs retain saved values or inherit the local `.env` configuration. No LangChain key is required.
5. Set action, time, and token limits. Keep the desktop browser hidden to watch it within the dashboard, or turn that option off to also open desktop windows.
6. **Save project**, then **Verify connections**. Source digest/deployment version, API contract, logical database separation, and read-only verifier settings are checked before execution.
7. Select **Run workspace**, then **Start run**. Only one dashboard-controlled run executes at a time.

The bundled task runner uses its prepared source manifest, UI selectors, task API, database tables and `user_a`/`user_b` identities. Account roles provide project context. Repository URLs are saved references and source evidence comes from the verified local folder. The selected workflow's checks determine reported coverage. Random exploration is supported for the full task workflow only.

## Live activity and reports

Agent cards and activity use the actual runner's saved state and tool/provider events, delivered through a session-protected server-sent event feed. The expandable browser uses Chromium `Page.startScreencast` from the active isolated test page. It shows real DOM changes, mouse movements, typing, and scrolling; it is not an iframe of a separate browser session. Credentials remain masked by password inputs. Frames pause while the browser is idle and the final captured frame remains available after a run.

**Stop** writes a cooperative cancellation signal. The current bounded operation may take up to its timeout to return; the next model/tool operation checks cancellation. The worker then reconciles and deletes only its own synthetic records, revokes its sessions, and writes the final report. Do not close the server process to stop a run. A live worker heartbeat also allows a restarted dashboard to rediscover an active worker.

**Show Report** opens actual assertions, observations, cleanup, specialist counts, evidence files, supported replay steps, and read source snippets. Causes remain unconfirmed when replay/source evidence is missing. **Test runs** includes existing CLI reports as well as dashboard runs; older CLI runs have no browser recording.

Use **Download client PDF** in a completed report for a summary of the checks, findings and cleanup. New runs keep JSON evidence for scoring and produce no Markdown report. PDF is generated on download or when preparing a configured delivery.

### Automatic Telegram delivery

1. Open [@BotFather](https://t.me/BotFather) in Telegram and use `/newbot`. Open your new bot's chat and press **Start** or send a message.
2. Add `QA_TELEGRAM_BOT_TOKEN` to the repository's ignored `.env`. Enter the bot token as the value locally. If you previously customized delivery, set `QA_REPORT_CHANNEL=telegram`.
3. Run `.\.venv\Scripts\python -m qa_poc.telegram` from the repository's root. It lists private chat IDs received by your bot. For your own dedicated bot, use the ID from your private chat as `QA_TELEGRAM_CHAT_ID` in `.env`.
4. Start a new dashboard run. The worker reads settings at completion and sends the PDF to that chat once. The completed report shows the API acceptance status. Use `QA_REPORT_CHANNEL=off` to disable delivery.

## Credential storage and local access

The dashboard binds to loopback. API requests require an HttpOnly, SameSite session cookie. Cross-origin requests and unexpected hosts are rejected; mutations require JSON. Content Security Policy disallows external scripts and framing. No credentials are returned to configuration forms, passed in process arguments, or included in public logs.

Saved project configurations and credential overrides are encrypted together in ignored `.local/dashboard/projects.bin` using Windows DPAPI, bound to the current Windows account. The configured `.env` remains the fallback and is not rewritten. The backend sends effective settings to an isolated runner over stdin. Readable runtime files contain only run metadata and already-redacted evidence. Run artifacts can still contain application data and source excerpts; use dedicated test environments. This is a local, single-user control panel, not a remotely hosted multi-user service.

## Verification

```powershell
.\.venv\Scripts\python -m pytest -q
$env:QA_INTEGRATION = '1'
.\.venv\Scripts\python -m pytest -q tests/test_integration.py
```

Dashboard unit checks cover encrypted secret preservation, session/origin guards, validation error redaction, evidence traversal protection, version mismatch rejection, cancellation, and authentication scheduling. Real end-to-end dashboard verification uses the actual PostgreSQL test application, Chromium frames, baseline assertions, cleanup, and configured Groq provider; these runs are kept distinct from unit-test doubles.
