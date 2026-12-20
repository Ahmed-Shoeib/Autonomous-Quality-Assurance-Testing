# QA Playground handoff

The hosted [QA Playground catalog](https://qa-playground-automation-testing.onrender.com/products) is the verified public target for this suite. Start with the [final QA Studio project inputs](../docs/qa-playground-v2.2-suite.json) and the [requirement matrix](../docs/qa-playground-v2-review.md). The inputs contain expected behavior. Keep the [evaluator results and answer key](../docs/qa-playground-v2-results.md) separate when giving the inputs to agents.

The final suite covers 30 requirements across 10 independently runnable projects. All 30 reached evidence-backed verdicts. 24 passed and six failed across five distinct defects. The results record keeps the failed provider and worker attempts alongside the conclusive runs.

- Public API run `run_c7da5a4440a2` executed all five required GET checks, passing four and detecting the seeded product-price JSON type mismatch.
- Auth runs `run_7ed496fa187d` and `run_22f8284687c1` passed the member lifecycle, independent guest redirect, and incorrect-password checks.
- Cart run `run_011e13629ac0` passed add, read, quantity update, reload, guest isolation, and removal. Use the final v2.2 cart project. Its reviewed expectations account for the rendered subtotal layout.

The verification dashboard ran locally on port 8089. Saved projects and raw runs are machine-local. Re-create the projects from the committed payloads after transfer and set the demo aliases as described in the review matrix. Older attempts used Groq Qwen 3.8 27B and hit quota. The final payloads record the live GPT-OSS model and budgets per project.

Direct database access, server-side session revocation and shared catalog or order writes remain outside verified coverage. The final benchmark was not launched.
