# Historical public seeded-defect target search

See the [QA Playground handoff](qa-playground-handoff.md) for the verified public suite.

## Resume here

> Continue the search for an existing **public** QA practice website. I want meaningful work for UI Explorer, API Explorer, Auth/DB, and Diagnosis, plus a documented defect answer key and controls so I can count catches, misses, false alarms, and blocked checks. Send the public URL and copyable QA Studio inputs. Keep the answer key separate from agent inputs. Verify that the real deployed site, API, credentials and data access work with the current runner before recommending them. Explain any missing capability instead of padding action counts. I will start the agent run myself. Keep code and benchmark execution unchanged unless I ask.

The user explicitly ruled out localhost as the **test target**. The existing QA Studio dashboard is a local tool. No authorized public all-four-agent target was confirmed before this handoff.

## Repository and local dashboard

- At the handoff, local `main` matched `origin/main` at `497085d`, the merge of [PR #2](https://github.com/omarnegm11/Autonomous-Quality-Assurance-Testing/pull/2). It contains Omar's agent upgrades and Karim's fixtures and PDF source appendix. Karim's actual remote branch was `karim-aref`.
- The merged tree matched the integration branch. The offline benchmark validator passed for 10 sites, 11 plans, 4 verification profiles and 12 scoring rows. The integration run had 146 passes, 1 failure and 1 skip. The dashboard cancellation test timed out during login and passed in isolation. The final focused dashboard, Telegram and diagnosis checks had 19 passes and 1 skip.
- QA Studio was started at `http://127.0.0.1:8080/` from merged `main` and verified to serve the source PDF controls. If needed, restart from the repo root with `.\.venv\Scripts\python.exe -B -m qa_poc.cli dashboard`. Local test servers on 8120 and 8121 and the extra dashboard on 8081 were stopped after the user ruled out local targets.
- The dashboard retains the client-summary PDF and a separate PDF with source. Telegram includes available source excerpts by default. Set `QA_REPORT_INCLUDE_SOURCE=false` locally to omit them. No credential values belong in the handoff.

## Toolshop evidence

The user supplied `qa-practice-websites.csv` in Downloads. Its final `toolshop-bugs` row describes a smoke check for the **Filters** marker. The first saved QA Studio project **Toolshop with Bugs** ran this check. Run `run_73bf0fb7dc29` passed with one deterministic Diagnosis assertion and zero model tokens.

The same project was updated with four reviewed checks. It reloads and checks the Search button label, waits for the Pliers checkbox, verifies the five products under Pliers, and checks descending price order. Read-only diagnosis replay and prioritization are enabled. The expected product list was checked against the standard Toolshop edition. The saved config validated as READY. This was configuration validation. No API, login, or DB checks are configured.

The user's next run `run_ae28ddd58a6f` finished with an objective failure. UI Explorer ran one model-driven reload and used 1,982 model tokens. Diagnosis recorded one assertion and reproduced the **Serch** label mismatch in a fresh replay. That replay is in the evidence even though it did not increment the dashboard action counter. Catalog readiness was inconclusive because the Pliers control never appeared. Both product checks were blocked. Independent page inspection confirmed the public storefront fetches catalog data from a separate API origin that the generic browser scope currently blocks. The filter and sort defects cannot be credited to this run. [Toolshop's published bug list](https://github.com/testsmith-io/practice-software-testing/blob/main/sprint5-with-bugs/testSessions/listOfBugs.md).

Dashboard projects and run artifacts are local state. A fresh chat on this laptop can inspect them if the state persists. A new machine may require recreating the project and transferring sanitized reports separately.

## Public candidates still under review

| Candidate | Evidence and remaining checks |
| --- | --- |
| [QA Playground storefront](https://qa-playground-automation-testing.onrender.com/) | Best lead for meaningful UI, authentication, same-origin API, and Diagnosis actions. The maintainer publishes customer accounts, API contracts, and a defect key. The hosted storefront did not load through the web research tool. A separate direct read-only probe was started, with no result captured before handoff. Recheck availability and allow for the documented cold start. The app uses SQLite and has no verified public PostgreSQL verifier credentials, so direct DB checks remain unsupported. [Project and sample accounts](https://github.com/KunalPS98/qa-playground#sample-accounts), [API reference](https://github.com/KunalPS98/qa-playground/blob/main/API.md), [defect key for the evaluator](https://github.com/KunalPS98/qa-playground/blob/main/BUGS.md). |
| [QA Vibes Practice Shop](https://qavibes.com/practice/shop?variant=clean) | Clean control, ten public variants, and a published scoring method. Good for measuring UI and login workflows with several interactions and evidence checks. The shop stores state in the browser. No compatible API or PostgreSQL verifier was confirmed. The lab's scorer expects Playwright-format results, so use the project's evidence to score separately unless an export is validated. [Variants, demo account and scoring rules](https://qavibes.com/practice). |
| [UPEX DOJO](https://dojo.upexgalaxy.com/) | Public UI, documented REST API and demo sign-in. Source lists PostgreSQL. No hosted read-only PostgreSQL connection or verified seeded-defect answer key was found. [Maintainer documentation](https://github.com/upex-galaxy/upex-dojo). |
| [Hasan Akdogan QA Practice](https://qapractice.hakdogan.com/) | Public practice UI, demo login and an API lab. Some endpoints are simulated in the UI. Direct API compatibility, published ground truth for the full Bug Playground and PostgreSQL verifier access were not verified. [Automation notes](https://qapractice.hakdogan.com/test-automation/), [API lab](https://qapractice.hakdogan.com/api-testing-lab/). |
| [Realbugz](https://www.realbugz.com/) | Seeded browser and API exercises exist. The downloadable SQLite data exercise is separate and cannot populate the current PostgreSQL verifier. |

## Scoring and next actions

1. Probe the preferred public candidate using documented functional routes. Verify semantic controls and approved read-only API responses. Use a supplied synthetic account for ordinary login. Confirm authenticated access fits the runner's session or configured verifier-token mechanism before counting it. Skip attempts that would affect other users, shared resources, or production data.
2. Prepare several distinct checks per available specialist. Examples include UI filter, sort, reload and product-detail assertions, approved API status and value checks, login and session observations, and evidence comparison or independent read-only replays. For DB coverage, obtain an authorized read-only PostgreSQL verifier for the same deployment. Identify unsupported routes and checks explicitly.
3. Keep clean expectations in the plan. Keep the answer key, observed defect signatures and control labels in a separate evaluator record. Count a caught defect only when evidence matches its signature. A failing clean control is a false alarm. A known defect with a conclusive tested check but no matching finding is missed. Track blocked, inconclusive and untested cases separately and state the denominator. Report precision as catches divided by catches plus false alarms, and recall with the prespecified in-scope defect denominator and coverage.
4. Send the public URL and the actual copyable objective, expected outcomes, test data, credential references and API inputs once verified. Include the supported role actions and any missing DB input. No public all-agent test or release benchmark was started during the search.

This public-site search is supplemental. The final 360 controlled, 45 public and 48 additional single-operator campaign remains unlaunched. Keep the [release gates](evaluation-release-progress.md) separate.
