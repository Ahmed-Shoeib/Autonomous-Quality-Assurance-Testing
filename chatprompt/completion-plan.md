# Final project completion plan

> Historical A–E completion plan. See the [approved upgrade plan](../docs/agent-upgrade-plan.md) and [evaluation decision](evaluation-scope-decision.md) for current priority and campaign scope.

## Scope and decisions

The project began as a four-specialist QA team for an authenticated task application. The approved extension is generic functional QA for structurally different controlled websites. A URL and plain-language objective are the entry point for browser testing. The tester supplies reviewable expected outcomes and optional synthetic test data. API, database and source evidence become available with approved connections and configuration. Supported targets must require zero per-target engine code changes. There is no guarantee of universal website coverage.

The browser scope includes multipage and JavaScript applications, standard controls, configured login forms, navigation, validation, asynchronously rendered content, filtering, CRUD and persistence checks. REST and read-only PostgreSQL are the deeper verification targets. External MFA, CAPTCHA, canvas-only interactions, real payments and irreversible production transactions are outside the guarantee. The project should stay a local, controlled QA system.

The initial proposal's five objectives remain binding for this plan: functional workflow testing, four cooperating specialists, UI/API/DB verification, reproducible evidence and source-supported findings, and comparative experiments. Preserve the existing reference application and its history. A–C are complete at their checkpoints. Phase C's generic interface is CLI-first; the dashboard displays its artifacts, with generic start/review controls deferred to E1. Phase D delivered the scoped generic cross-layer checks, fresh-context replay and run-owned reconciliation described in its acceptance record. Optional single-agent comparison measures the value of the four-specialist design rather than adding artificial specialists; the original E5 plan includes that experiment.

Lecture 1 slide 2 gives the final project 50% of the course mark and describes building an agent for a real task. No detailed rubric, deadline, availability roster or grading threshold was supplied. The initial project deck and Lectures 1–5 were reviewed as reference material through embedded slide text; visual-only slides were not independently verified. The mapping is PEAS and observable performance (Lecture 1), layered observation/tool actions and state (Lecture 2), shared blackboard and centralized coordination (Lecture 3), and dependency/resource coordination (Lecture 4). Lecture 5 does not require adding swarm algorithms. Keep four meaningful specialists, and explain the difference between in-run adaptation, deterministic scheduling, and learning. These thresholds are proposed engineering criteria accepted by the user for planning.

## Priorities and delivery

P0 is foundational, P1 is essential implementation, and P2 is essential evaluation/integration/submission. Estimates are the original focused person-days, around six focused hours per day, with L/M/H denoting low/medium/high uncertainty. These were planning estimates for the original full effort. Actual schedule and remaining availability are unknown.

### A · Reproduce and stabilize — complete

| ID | Priority, dependencies, effort | Deliverable and acceptance |
| --- | --- | --- |
| A1 | P0 · none · 1–2d M | Reproduce dependencies, Git, Chromium and separate PostgreSQL roles. Doctor succeeds and reference setup is documented. |
| A2 | P0 · A1 · 1–2d L | Record original checks, coverage, baseline comparisons and logs. Clean has nine passes; seeded visibility and ownership defects reproduce with cleanup. |
| A3 | P0 · A1 · 2–3d M | Unify preflight and workflow permissions, make failures reportable, handle cleanup and exit codes. Verify negative configuration, cancellation and live model operation. |

### B · Generalize the architecture — complete

| ID | Priority, dependencies, effort | Deliverable and acceptance |
| --- | --- | --- |
| B1 | P0 · A2 · 2–3d M | Shared target, objective, plan, observation, assertion and evidence contracts. Validate profiles, IDs and dependencies. |
| B2 | P0 · B1 · 3–5d H | Extract task adapter and capability detection. Generic browser initializes on an unfamiliar site without task-specific endpoints. |
| B3 | P0 · B1 · 2–3d M | File-backed state for browser-only use and separate PostgreSQL snapshot storage for task workflows. Browser initialization needs no task password, target DB or source. |
| B4 | P0 · B1 · 2–4d M | Per-run assertions and prerequisites with backwards-compatible reports. A new assertion appears without editing global task rules and failed prerequisites block dependents. |

### C · Generic perception, planning and execution — complete

| ID | Priority, dependencies, effort | Deliverable and acceptance |
| --- | --- | --- |
| C1 | P1 · B2 · 3–5d H | Semantic roles/labels, visible text and per-observation references. Identify useful controls without hardcoded selectors or test IDs. |
| C2 | P1 · C1 · 3–5d H | Navigate, click, fill, select, toggle, submit, reload and wait on conditions. Exercise multi-step forms, delayed state and re-rendered controls. |
| C3 | P1 · B1/B4 · 4–6d H | Model-drafted, reviewable plans with expectations and dependencies. Original proposed coverage was 20 representative objectives; checkpoint demonstrated real generation and approval on controlled fixtures. Carry broader coverage into E3/E5. |
| C4 | P1 · B2/C3 · 3–5d H | Capability and dependency-aware scheduling. Execute browser and authentication work with evidence-linked deterministic verdicts; preserve the bundled full-stack task scheduler. |
| C5 | P1 · B3/C2 · 2–4d M | Configured account aliases and isolated browser sessions. Native and JavaScript logins, private field handling and signed-out guest check. |
| C6 | P1 · C2/C4 · 3–4d H | Bounded replanning, stale-reference recovery, progress limits, cancellation and uncertain-submit handling without duplicate POSTs. Exercise failure injection and preserve cleanup outcomes. |

The C checkpoint is a reviewed live plan on an unfamiliar site with meaningful interaction and evidence. The follow-up closed the quota-blocked Studio verification via another Groq model and verified the library with a high-level objective. This is checkpoint evidence; the broader generalization benchmark remains E.

### D · Complete deep verification and diagnosis — next

| ID | Priority, dependencies, effort | Deliverable and acceptance |
| --- | --- | --- |
| D1 | P1 · B2/B4 · 3–5d H | Configurable OpenAPI/REST, reviewed operations, shared entity references and response evidence. Two distinct configured schemas pass expected status/value checks. |
| D2 | P1 · B3/B4 · 2–4d M | Declarative read-only table/key/field mappings. Two unrelated models verified, write checks rejected and variables parameterized. |
| D3 | P1 · B4/C1 · 3–5d H | Independent UI/API/DB verdicts for observed values, state, persistence and responses. Positive, negative and insufficient evidence produce correct outcomes. |
| D4 | P1 · C2/C4/D3 · 3–5d H | Record and replay approved workflows in fresh sessions. Confirm supported injected failures across at least three applications and explicitly report replay outcome and uncertainty. |
| D5 | P1 · D4 · 2–4d H | Optional read-only source inventory/version binding. Show grounded findings on two applications, block mismatches and preserve unconfirmed status without support. |
| D6 | P1 · B2/C2/D1 · 2–4d H | Track run-owned business records, safely reconcile uncertain mutations and run configured cleanup. Preserve unrelated data and report unresolved results honestly. |

D checkpoint: execute an unfamiliar full-stack workflow with UI/API/DB evidence and a supported diagnosis. Prove generic configuration across unrelated applications, not just the bundled adapter. Verified scope and deferred criteria are in [Phase D progress](phase-d-progress.md).

### E · Dashboard, evaluation and integration — pending

| ID | Priority, dependencies, effort | Deliverable and acceptance |
| --- | --- | --- |
| E1 | P1 · B1/B3/C3 · 3–5d M | Dashboard capability-aware configuration and test-plan review. All three capability levels usable without source edits or per-target dotenv edits. |
| E2 | P1 · B4/D3 · 2–4d M | Generic requirement coverage, timeline, evidence, replay, comparisons and limitations. Every planned check has a terminal outcome and evidence or a documented explanation. |
| E3 | P1 · B1 · 5–8d H | Independent five-target benchmark with at least 25 scenarios, seeded variants and one held-out application. |
| E4 | P2 · C4/D3/E3 · 3–5d H | Generic evaluation harness and fixed/random/model baselines under equivalent budgets and reset conditions. Machine-readable outcomes, coverage, duration, actions and tokens. |
| E5 | P2 · D4/E2/E4 · 4–7d H | Repeated real-model evidence and single-agent comparison. Publish per-scenario data, including blocked runs and negative findings. |
| E6 | P2 · all essential tasks · 3–5d M | Final integration and regression, CI checks, failure injection and second-machine setup. All required checks and thresholds pass, with ground-truth reconciliation. |
| E7 | P2 · E5/E6 · 2–4d M | Final architecture, PEAS, setup, experimental results, limits and contribution record. Demonstrate unfamiliar target, real defect, cooperation, recovery and report; all members can defend the design. |

The [Phase E execution plan](phase-e-execution.md) expands these tasks, including independent ground truth, provenance and integration gates.

Original budget A 4–7, B 9–15, C 18–29, D 15–27 and E 22–38 person-days, total 68–116. These figures are planning estimates, not effort already spent.

## Five-member ownership

| Member | Primary work | Main shared interface |
| --- | --- | --- |
| 1 · Integration | A1–A3/B1–B4, shared resource/cleanup lifecycle and E6. Maintain compatibility and integrate milestones. | Target/capabilities, storage, adapter lifecycle, versioning |
| 2 · Browser | C1/C2 and browser parts of C5/C6; assist D4 in replayable actions. | Page observations, reference semantics, actions and browser recovery |
| 3 · Agent planning | C3/C4 and agent parts of C6; single-agent ablation configuration. | Objective-to-plan contract, dependencies, routing and decisions |
| 4 · Deep QA and diagnosis | C5 coordination, D1–D5 and target-specific D6. Member 1 owns shared cleanup/version contracts and Member 2 owns browser interaction. | Assertions, identity, cross-layer evidence, replay and diagnosis |
| 5 · Evaluation and usability | E1–E5, reporting and E7 coordination, independent fixtures and held-out ground truth. | Dashboard configuration, report presentation and evaluation metrics |

Integrate common contracts first, preserve the reference regression throughout, and integrate one second-application workflow before parallel work fans out. Each member should run and explain the whole system, show evidence from their own work and review another member's subsystem.

## Final acceptance and experiment matrix

Use a conventional multipage forms site, an asynchronous shopping SPA, a synthetic multi-step booking app, the bundled authenticated task app and an independently prepared authenticated portal with a different API and database model. Vary layouts, controls, routes, identities and persistence. Keep the portal held out until the evaluation release is frozen. At least two applications use configured UI/API/DB verification. Provider credentials and test secrets stay local.

Proposed acceptance is five objectives per site, three live clean repetitions each (at least 75 trials), three repetitions of each seeded-defect scenario, zero target-specific engine edits, at least 85% overall clean objective completion and at least 75% per site, at least 80% defect recall and at least 90% defect precision. Publish counts and rates with blocked supported runs included in denominators. A passing verdict needs observable evidence. Unsupported cases and uncertain cleanup must be explicit.

Run the original three builds using baseline, seeded random and autonomous modes at least three times each (27 total). Clean expects nine passes, visibility expects `TASK_PERSISTENCE` and `TASK_EDIT`, ownership expects `OWNER_ONLY_EDIT`. Compare a single-agent version on a representative subset under equivalent tools and limits. Inject slow loads, re-renders, missing controls, auth errors, browser closure, cancellation, provider limits, uncertain submissions and source mismatches.

Completion covers requirements, validated capabilities, reliability, evidence, setup on two machines, onboarding, regression/benchmark results and a final live demonstration. Measure requirement and objective coverage, precision/recall, false positives, reproduction and recovery, evidence completeness, time/actions/tokens/cost, and cleanup. Optional items include extra browsers/DB engines, accessibility and visual regression, cross-run learning, issue tracker exports, parallel specialists and advanced retrieval. Swarm methods, production repair and enterprise rollout have no current requirement.
