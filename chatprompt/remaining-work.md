# Remaining work

The [QA Playground handoff](qa-playground-handoff.md) records the verified public suite and the remaining access requirements. The final release benchmark is separate.

**Phase E has started.** See [Phase E progress](../docs/phase-e-progress.md) for the dashboard and comparison pilot. Phase D is checkpoint-complete. Review its [D1–D6 acceptance reconciliation](phase-d-progress.md) and the [Phase E execution plan](phase-e-execution.md) before starting. The historical implementation plan is retained in [completion-plan.md](completion-plan.md).

## Carry-forward limits

- D1 configured same-origin GET status/field checks and optional OpenAPI operation presence passed on two schemas. Full contract validation, general endpoint discovery and generic API mutations remain outside the checkpoint. Agree which GET-based conditions the benchmark will score.
- D2 read-only PostgreSQL mapped a key and a field across two models. Unsupported data models or missing verifier access need an explicit evaluation classification. D3 deterministic comparators cover the documented evidence shapes. Broader operators/state evidence and benchmark-wide coverage remain unverified.
- D4 verified read-only fresh-context replay across three fixtures. Authentication- or submission-dependent generic replay remains inconclusive, and replaying an exported trace in a later run is not delivered. Keep these limitations visible in E2, E3 and E5; never replay an uncertain write to raise coverage.
- D5 matched reviewed source hints on two fixtures. Independent causal verification and blind localization remain separate work. Hide seed locations and hint-derived answers from benchmark agents. Track any assisted diagnosis as a separate condition.
- D6 configured conditional cleanup verified known synthetic records and preserved unrelated rows. Studio's server-side session revocation remains unverified and application-data status remains unresolved. Its login POST is evidence of authentication state, with no evidence of a created business record. Missing ownership and abrupt process termination still require explicit unresolved reporting and operator reconciliation.
- Groq quota and tool-generation rejection remain possible. Record provider settings and every attempt. No official detailed rubric, deadline or provider budget was supplied. Benchmark acceptance and final submission remain unverified.

## Phase E sequence

E1/E2 integrate dashboard entry and reporting. E3 independently defines varied fixtures and private truth. E4 creates comparable baselines and machine-readable runs. E5 runs repeated live experiments and single-agent comparison after a freeze. E6 verifies regression, reliability, and clean setup on a second laptop. E7 assembles the academic submission and demonstration. The [execution plan](phase-e-execution.md) contains each task's ownership, dependencies and measurable acceptance.


## Current upgrade and evaluation work

Use the [updated release readiness table](evaluation-release-progress.md) and [version-two runbook](../docs/evaluation-release-v2.md) for current gates and exact commands. Hosted Phase 4 diagnosis and the normal signed-out browser's denied access are verified. External evaluator receipts, second-laptop reproduction and final measurement remain open.

Read the [approved upgrade plan](../docs/agent-upgrade-plan.md), [scope decision](evaluation-scope-decision.md), [Phase 0 progress](upgrade-phase-0-progress.md), [Phase 1 progress](upgrade-phase-1-progress.md), [Phase 2 progress](upgrade-phase-2-progress.md), [Phase 3 progress](upgrade-phase-3-progress.md), and [Phase 4 progress](upgrade-phase-4-progress.md). The next stage is evaluation integration under the revised scope. Phase 3 delivered read-only row cardinality and a compatible session-store audit. Direct endpoint rejection and a deployed defective-logout test remain unverified. Phase 4 delivered scoped replay prioritization and coverage and issue reporting, with hosted-provider measurement outstanding. The release notes below describe the former campaign. The revised campaign requires a versioned seal and launch procedure.

## Historical resume sequence

1. Read [the latest evidence](../docs/phase-e-progress.md) and [the campaign procedure](../docs/phase-e-benchmark.md). The bundled tasks and synthetic booking are the designated full-stack targets.
2. Assign the [independent contributor and evaluator work](../docs/phase-e-contributor-assignment.md). Start with the [case review](../docs/phase-e-case-review.md) and the 20 tested, unapproved first-party candidates, including all five bundled-task objectives. Obtain the independently authored deployment, fixture digest, five portal jobs and repeatable clean/seeded resets. The evaluator still needs all private truth and signatures, deployed reset receipts, the 450 approved instances and recorded runner access checks.
3. Use the [launch and recovery runbook](../docs/phase-e-launch-runbook.md) and [resource estimate](../docs/phase-e-resource-estimate.md). Hold launch until approvals, deployment resets and access checks are recorded. Then seal and run the generic matrix, separate task reference and matched single-operator arm. Preserve provider limits, blocked trials and unresolved cleanup. Compare raw metrics with the original thresholds.
4. Complete release regression and verify on the second laptop. Replace provisional entries in the [academic evidence pack](../docs/phase-e-evidence-pack.md) with frozen results and confirmed team contributions.

Keep the [SauceDemo rehearsal](../docs/phase-e-public-site.md) in a separate public-site cohort and rebuild the runner with the recorded navigation timeout change before the release seal.
