# Resume the Autonomous QA Testing Agent

This repository is a five-student final project for Designing Intelligent Agents. The goal is evidence-backed functional QA on structurally different, authorized test websites. A tester can supply a URL, an objective in ordinary language and expected outcomes. Specialized agents cooperate where the available evidence supports it. Browser-only use starts without application credentials, database access or source. Authorized test accounts, API access, a read-only verifier and matching source enable deeper checks.

The final project includes browser interactions, authentication and isolated sessions, UI/API/database consistency, deterministic assertion verdicts, evidence-linked reports, reproducible failure replay and source-supported diagnosis where available. It also includes reliable cancellation and cleanup, an understandable CLI/dashboard, a controlled generalization benchmark, and comparisons among fixed, seeded random and autonomous modes. The bundled task app is a reference and regression target. Generic support is defined by the tested capability matrix in the plan.

## Reading order

1. **This file** establishes scope and the restart point.
2. [Setup on a new laptop](setup-on-new-laptop.md) and [workspace state](workspace-state.txt) explain how to obtain the code and handoff before installing.
3. [Session progress](session-progress.md) distinguishes implementation and evidence. [Phase A](phase-a-progress.md), [Phase B](phase-b-progress.md) and [Phase C](phase-c-progress.md) are local copies of the detailed records. [Evidence summary](evidence-summary.json) retains selected results without raw traces.
4. [Completion plan](completion-plan.md) preserves the full roadmap and five-member ownership.
5. [Remaining work](remaining-work.md) provides the starting sequence, implementation boundaries and acceptance checks for D1–D6 and E1–E7.

Links to `../runs/` and `../.local/` inside the copied phase records refer to optional artifacts on the previous machine. The copies and evidence summary stand on their own. Repository links and commands assume the repository root.

## Current status

| Phase | Status |
| --- | --- |
| A, reproduce and stabilize | Complete. Fixed three-build baseline, cleanup and full live nine-assertion task run verified. |
| B, generalize architecture | Complete. Shared contracts, standalone browser initialization, task adapter extraction, dynamic assertion dependencies, file persistence and historical reporting verified. |
| C, generic perception, planning and execution | Complete at its checkpoint. Live Studio authentication and guest isolation passed. A live library run used a high-level objective and separately supplied data and expected outcomes. Deterministic Chromium tests exercised failures, dependencies and recovery. |
| D, deep verification and diagnosis | Next. No implementation carried forward. Two exploratory modules from an interrupted turn were removed at the user's direction. |
| E, dashboard, evaluation and final integration | Pending. |

Phase C's generic entry point is a reviewed CLI workflow for controlled, same-origin targets, with named Playwright contexts and a deterministic evidence verifier. Server-side revocation in the successful Studio run remains unverified and its application-data status is unresolved. Its login POST is evidence of session activity. The library fixture deliberately retained its one reservation until teardown. Generic API/DB adapters, reusable replay, matching-source diagnosis and business-resource reconciliation remain Phase D work.

The bundled task workflow has four LangChain/LangGraph specialists, PostgreSQL verification, replay and source evidence designed for that fixture. The generic path uses a file-backed blackboard, reviewed plans, browser and authentication execution roles, and deterministic verification. Both paths use the shared runner and report writer. The existing dashboard still starts task workflows and can display saved generic evidence.

## Continue Phase D

Confirm the transferred checkout contains the uncommitted phase A–C changes in the inventory. Restore prerequisites and run the existing deterministic suite on the new laptop. Use the recorded results as a baseline. Start D1–D3 on two unrelated controlled applications, establish the evidence interfaces, and build D4–D6 with fresh-session replay, version binding and verified run ownership. Keep browser-only runs and historical reports working. Document checks and any credentials or provider blockers. Stop at the D checkpoint.

## Copy into the new Codex conversation

> Read `chatprompt/START_HERE.md` and follow its reading order. This checkout contains the uncommitted work from Phases A–C. Continue Phase D, tasks D1–D6, using the saved completion plan and remaining-work acceptance criteria. Verify setup and the existing baseline on this laptop, then implement and test generic functional API/DB verification, evidence evaluation, replay in fresh sessions, optional matching-source diagnosis, and configured run-owned cleanup across unrelated controlled applications. Preserve browser-only and bundled task behavior and historical reporting. Carry forward Studio's unresolved application-data status and unverified server-session revocation. A login POST indicates session activity and by itself establishes no business record. Keep deterministic and live evidence distinct and record provider settings and blockers. Use credentials only from local configuration and keep them out of chat, reports and commits. Update the progress documentation. Stop before Phase E. Do not commit, push or discard work without my instruction.
