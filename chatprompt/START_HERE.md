# Resume the Autonomous QA Testing Agent

This five-student final project implements evidence-backed functional QA on controlled websites. A tester supplies a URL, a plain-language objective and approved expected outcomes. Browser-only runs work without target database access. Optional approved API, PostgreSQL and source profiles add deeper evidence. The bundled task application is a full-stack reference and regression target. The final project also needs a dashboard workflow, independent varied evaluation, reproducible setup and submission evidence.

## Read in order

1. [Setup and transfer](setup-on-new-laptop.md) and [workspace state](workspace-state.txt) identify the published base. Consult current Git status for later uncommitted Phase D and E work.
2. [Session progress](session-progress.md) describes the implementation and evidence, with copies of the [Phase A](phase-a-progress.md), [Phase B](phase-b-progress.md), [Phase C](phase-c-progress.md) and [Phase D](phase-d-progress.md) records. The [sanitized evidence summary](evidence-summary.json) survives transfer without raw local artifacts.
3. [Completion plan](completion-plan.md) preserves A–E scope and five-member ownership. [Remaining work](remaining-work.md) summarizes the carry-forward limits.
4. [Phase E execution plan](phase-e-execution.md) defines E1–E7, evaluator separation, ownership and acceptance gates.
5. [Case and reset review](../docs/phase-e-case-review.md), [contributor assignment](../docs/phase-e-contributor-assignment.md) and [launch runbook](../docs/phase-e-launch-runbook.md) identify available job drafts, blocked deployment inputs and the exact release procedure. Read [measured resource estimates](../docs/phase-e-resource-estimate.md) before scheduling provider time.
6. [SauceDemo public-site rehearsal](../docs/phase-e-public-site.md) records live generalization evidence separately from the controlled benchmark. Keep the independent portal and seeded campaign gates in place.

Links to ignored runs or local fixtures refer to optional artifacts on the original machine. The local copies and summaries are sufficient for orientation.

## Status

| Phase | Status |
| --- | --- |
| A | Complete. Stabilization, three-build regression and live task verification. |
| B | Complete. Generic contracts, browser-only startup and task adapter continuity. |
| C | Complete. Live library interaction and Studio member/guest verification with reviewed browser plans. |
| D | **Checkpoint-complete with limits.** Two configured API/DB data models, three fixture replay targets, matched source hints, conditional cleanup and a live dispatch workflow. The detailed reconciliation identifies deferred acceptance items. |
| E | **In progress.** The dashboard, readiness pilot and 20 clean generic first-party candidates are verified in development. The independent portal, deployed evaluator signoff, final measurement and second-laptop reproduction remain open. See [Phase E progress](../docs/phase-e-progress.md). |

The live dispatch model selected browser actions. Cross-layer reads, verdicts, replay outcomes, source matching and cleanup were deterministic. Reviewed source hints identify likely locations; independent causation remains a separate question. Studio's server-session revocation remains unverified and its application-data outcome unresolved.

## Prompt for the next Codex chat

> Read this handoff and the linked Phase E progress and benchmark procedure. Continue the pending E1-E7 gates from the current checkout. Preserve earlier failed attempts. Coordinate the independent portal and oracle, verify access isolation before sealing, and run the frozen comparisons and single-operator arm with recorded settings. Keep model decisions, deterministic verdicts and source attribution distinct. Complete second-machine verification and the evidence pack after measurement. Keep credentials local and take Git actions only if requested.
