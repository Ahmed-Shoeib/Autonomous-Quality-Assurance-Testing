# Remaining work and Phase D starting sequence

Phases A–C are closed. See [the full plan](completion-plan.md) for estimates, ownership and final acceptance. The initial proposal used a task app as its reference. Use separate, authorized synthetic fixtures for new capability proofs.

## Phase D

| ID | Deliverable and dependencies | Acceptance |
| --- | --- | --- |
| D1 | Configured REST/OpenAPI checks and response evidence. Depends on B2/B4. Extend target capabilities and shared evidence rather than teaching the generic runner task endpoints. | Demonstrate two unrelated API schemas via configuration and preserve the task adapter. Verify allowed operations, status and fields, linked to actual entities discovered in the run. |
| D2 | Declarative PostgreSQL mappings for tables, keys and values. Depends on B3/B4. Use a dedicated read-only verifier and parameterized values. | Verify two unrelated data models. Confirm the verifier rejects writes and the generic interface has no model-supplied unrestricted SQL. |
| D3 | Independent evaluators for observed UI values/states, HTTP status/fields and stored rows. Depends on B4/C1. | Positive, negative and insufficient-evidence cases yield the appropriate outcomes. Unavailable capabilities remain explicit. Every verdict cites evidence or a blocking reason. |
| D4 | Save and replay approved, observed actions in fresh sessions with controlled test data. Depends on C2/C4/D3. | Verify supported seeded failures across at least three applications and record the starting state, action evidence and reproduced, not reproduced or inconclusive outcome. Missing evidence leaves the original cause unconfirmed. |
| D5 | Optional read-only source inspection with an approved inventory and matching deployment version. Depends on D4. | Show grounded findings on two applications. Exercise version mismatch and source drift. Require actual source reads and linked replay evidence before assigning a likely location. |
| D6 | Track business records proven to be run-owned, provide configured cleanup and reconcile uncertain requests. Depends on B2/C2/D1. | Verify cleanup removes only provably owned synthetic records, preserves unrelated records and reports unresolved effects honestly. Record browser closure, session revocation and application-data disposition independently. |

Suggested execution order

1. Read `qa_poc/contracts.py`, `workflow_contracts.py`, `schemas.py`, `browser_workflow.py`, `browser_actions.py`, `runner.py`, `reporting.py` and `storage.py`. Inspect `task_adapter.py` for the existing working API, DB, replay and cleanup behavior.
2. Draft the narrow optional connection/configuration interfaces. Use fixtures with unrelated schemas and data models. Preserve the existing CLI and backward-compatible report fields.
3. Build D1 and D2 against the fixtures. Implement D3 so real evidence drives verdicts before enabling replay.
4. Implement D4 and D5 with fresh contexts and checked source versions. Develop D6 tracing in parallel after the ownership contract is defined, then test uncertainty, cancellation and interrupted cleanup together.
5. Run `QA_INTEGRATION=1` tests, the standalone three-build task comparison and new cross-application verification. Record separately any real provider run. Do one complete second-application UI/API/DB and diagnosis demonstration and check each D acceptance test. Update docs and stop before E.

## Phase E

| ID | Deliverable and dependencies | Acceptance |
| --- | --- | --- |
| E1 | Capability-aware dashboard controls for objectives, reviewable plans and optional connections. B1/B3/C3. | Configure all three capability levels through the dashboard without per-target source or dotenv edits. |
| E2 | Generic requirement coverage, evidence timeline, screenshots, reproduction, comparison and limitations. B4/D3. | Every planned assertion has a terminal verdict linked to evidence or a clear missing-evidence reason. Existing report readers still work. |
| E3 | Five-target independent fixture matrix with clean and defective variants and ground-truth manifests. B1. | At least 25 scenarios across five structurally different targets, with one independently prepared held-out target. |
| E4 | Generalize the evaluator and fixed, random and autonomous baselines. C4/D3/E3. | Equivalent starting states, documented budgets and machine-readable results for coverage, detection, elapsed time, actions, tokens and estimated cost. |
| E5 | Repeated live evaluation, original three-build comparison and single-agent ablation. D4/E2/E4. | Publish every attempt, including blocked and failed runs, per-target metrics and thresholds from the completion plan. |
| E6 | Final integration, regression, failure injection, automated checks and second-machine setup. All essential implementation work. | Required suites and benchmark thresholds pass, reports reconcile with independent ground truth, and clean checkout setup works on two machines. |
| E7 | Academic submission and demonstration. E5/E6. | Architecture, PEAS, scope, experiments, limitations and contribution documentation. All five people explain the end-to-end design and demonstrate real execution evidence. |

## Open limits

- The Studio auth run closed two local contexts. Server-side session revocation remains unverified. Its application-data status is unresolved. No evidence establishes a created business record. The library fixture retained one known reservation intentionally until teardown.
- Generic Phase C navigation and state handling are limited to reviewed, origin-scoped browser actions. Plans use approved aliases and explicit observations. Production payments, external action flows, CAPTCHA and external MFA are outside the guaranteed scope.
- Groq can return HTTP 429 beyond the wait cap and HTTP 400 tool-generation rejections. The earlier failures remain documented. Keep rate and model settings attached to each live report, preserve budgets for comparisons, and treat deterministic checks as separate evidence. Model access and quota may differ on the new laptop.
- No official detailed rubric, submission deadline, individual availability or fixed provider budget was supplied. The proposed engineering thresholds were accepted as the planning standard.
- Enrollment/course files, historical runs and credential configuration are local material. See the setup guide before transferring any evidence.
