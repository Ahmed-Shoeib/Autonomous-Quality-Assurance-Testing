# QA Playground v2 dashboard results

[Review matrix](qa-playground-v2-review.md) · [Final dashboard projects](qa-playground-v2.2-suite.json)

All recorded checks ran through QA Studio workers. The first pass used Groq Qwen 3.8 27B. Groq requested a wait of about 864 seconds, outside the configured retry window. The public API continued through its deterministic required checks. The second pass used Groq GPT-OSS 20B with low reasoning on the same reviewed scope. No original project was edited.

## Attempts and specialist activity

| Dashboard run | Project | Execution | Objective | UI | API | Auth/DB | Diagnosis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `run_1c718ad93ff1` | 01 - Public navigation | BLOCKED | BLOCKED | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_8f58ec54940f` | 02A - Search and category | BLOCKED | INCONCLUSIVE | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_4bfec67aea9d` | 02B - Price sorting | BLOCKED | INCONCLUSIVE | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_c90f9c769098` | 03 - Public API | FINISHED | FAIL | 0 model / 0 tools | 0 model / 5 tools | 0 model / 0 tools | 0 model / 1 tools |
| `run_f7be7ff559ba` | 04A - Contact valid data | BLOCKED | INCONCLUSIVE | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_4d698a85155a` | 04B - Contact required fields | BLOCKED | INCONCLUSIVE | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_dfa7a01bb222` | 04C - Contact plus-address | BLOCKED | INCONCLUSIVE | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_46034e8ef767` | 05 - Authenticated session lifecycle | BLOCKED | BLOCKED | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_8acbd90f34ea` | 06 - Rejected credentials | BLOCKED | INCONCLUSIVE | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_a568c591f310` | 07 - Session cart CRUD | BLOCKED | BLOCKED | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 0 tools |
| `run_b42eac724496` | 01 - Public navigation | FINISHED | FAIL | 4 model / 4 tools | 0 model / 1 tools | 0 model / 0 tools | 0 model / 5 tools |
| `run_9828bfa8231c` | 02A - Search and category | FINISHED | FAIL | 3 model / 3 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 3 tools |
| `run_50a0cff0938d` | 02B - Price sorting | FINISHED | FAIL | 2 model / 2 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 2 tools |
| `run_c7da5a4440a2` | 03 - Public API | FINISHED | FAIL | 0 model / 0 tools | 1 model / 5 tools | 0 model / 0 tools | 0 model / 1 tools |
| `run_ebaffb0e8112` | 04A - Contact valid data | FINISHED | PASS | 5 model / 5 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 1 tools |
| `run_52a0fec30dc4` | 04B - Contact required fields | FINISHED | PASS | 1 model / 1 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 1 tools |
| `run_512c461791a7` | 04C - Contact plus-address | FINISHED | FAIL | 5 model / 5 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 1 tools |
| `run_7ed496fa187d` | 05 - Authenticated session lifecycle | FINISHED | PASS | 4 model / 4 tools | 0 model / 0 tools | 3 model / 3 tools | 0 model / 5 tools |
| `run_22f8284687c1` | 06 - Rejected credentials | FINISHED | PASS | 0 model / 0 tools | 0 model / 0 tools | 5 model / 5 tools | 0 model / 1 tools |
| `run_35aee976e531` | 07 - Session cart CRUD | FINISHED | BLOCKED | 8 model / 8 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 1 tools |
| `run_ee16dcb3f6ab` | QA Playground v2.1 07 - Session cart CRUD | FINISHED | FAIL | 4 model / 4 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 3 tools |
| `run_011e13629ac0` | QA Playground v2.2 07 - Session cart CRUD | FINISHED | PASS | 9 model / 9 tools | 0 model / 0 tools | 0 model / 0 tools | 0 model / 7 tools |

The role columns distinguish accepted live model decisions from tool events. Deterministic verdicts and replays do not inflate the model-choice count. Diagnosis may have model choices and comparative evidence alongside tool events.

## Requirement verdicts

| Requirement | Outcome | Run | Evidence availability |
| --- | --- | --- | --- |
| `NAV-01` | PASS | `run_b42eac724496` | `browser_evidence/action_0002.json` |
| `NAV-02` | PASS | `run_b42eac724496` | `browser_evidence/action_0004.json` |
| `NAV-03` | PASS | `run_b42eac724496` | `browser_evidence/action_0006.json` |
| `NAV-04` | PASS | `run_b42eac724496` | `browser_evidence/action_0008.json` |
| `NAV-05` | FAIL | `run_b42eac724496` | `browser_evidence/action_0009.json`, `api_evidence/deep_pricing_response.json` |
| `CAT-01` | PASS | `run_9828bfa8231c` | `browser_evidence/action_0002.json` |
| `CAT-02` | FAIL | `run_9828bfa8231c` | `browser_evidence/action_0004.json` |
| `CAT-03` | PASS | `run_9828bfa8231c` | `browser_evidence/action_0006.json` |
| `CAT-04` | FAIL | `run_50a0cff0938d` | `browser_evidence/action_0002.json` |
| `CAT-05` | FAIL | `run_50a0cff0938d` | `browser_evidence/action_0004.json` |
| `API-01` | PASS | `run_c7da5a4440a2` | `api_evidence/deep_catalog_status.json` |
| `API-02` | PASS | `run_c7da5a4440a2` | `api_evidence/deep_mouse_price.json` |
| `API-03` | FAIL | `run_c7da5a4440a2` | `api_evidence/deep_keyboard_price.json` |
| `API-04` | PASS | `run_c7da5a4440a2` | `api_evidence/deep_hub_name.json` |
| `API-05` | PASS | `run_c7da5a4440a2` | `api_evidence/deep_missing_product.json` |
| `FORM-01` | PASS | `run_ebaffb0e8112` | `browser_evidence/action_0006.json` |
| `FORM-02` | PASS | `run_52a0fec30dc4` | `browser_evidence/action_0002.json` |
| `FORM-03` | FAIL | `run_512c461791a7` | `browser_evidence/action_0006.json` |
| `AUTH-01` | PASS | `run_7ed496fa187d` | `browser_evidence/action_0004.json` |
| `AUTH-02` | PASS | `run_7ed496fa187d` | `browser_evidence/action_0006.json` |
| `AUTH-03` | PASS | `run_7ed496fa187d` | `browser_evidence/action_0008.json` |
| `AUTH-04` | PASS | `run_7ed496fa187d` | `browser_evidence/action_0010.json` |
| `AUTH-05` | PASS | `run_7ed496fa187d` | `browser_evidence/action_0012.json` |
| `AUTH-06` | PASS | `run_22f8284687c1` | `browser_evidence/action_0006.json` |
| `CRUD-01` | PASS | `run_011e13629ac0` | `browser_evidence/action_0002.json`, `browser_evidence/action_0004.json` |
| `CRUD-02` | PASS | `run_011e13629ac0` | `browser_evidence/action_0005.json` |
| `CRUD-03` | PASS | `run_011e13629ac0` | `browser_evidence/action_0009.json` |
| `CRUD-04` | PASS | `run_011e13629ac0` | `browser_evidence/action_0011.json` |
| `CRUD-05` | PASS | `run_011e13629ac0` | `browser_evidence/action_0013.json` |
| `CRUD-06` | PASS | `run_011e13629ac0` | `browser_evidence/action_0015.json` |

**Final coverage** 30 of 30 requirements received evidence-backed verdicts. 24 passed and six failed across five distinct defect behaviors. Both price-sort directions exercise the same defect.

| Finding | Evidence |
| --- | --- |
| Broken Pricing link | NAV-05. The link was visible and the approved GET returned HTTP 404. |
| Case-sensitive quick filter | CAT-02. Lowercase `mouse` hid Wireless Mouse. The exact-name control passed. |
| Reversed price sorting | CAT-04 and CAT-05. The recorded URL and selected control prove each direction was applied before the product-order assertion. |
| Inconsistent API price type | API-03. API Explorer received HTTP 200 with string `"59.99"` instead of number `59.99`. The public API project passed its four other required checks. |
| Plus-address rejection | FORM-03. The form rejected the valid synthetic plus address. Ordinary address and blank-form controls passed. |

The cart's first live attempt stalled on model control selection. The next run verified cart creation but the subtotal matcher expected a space where Chromium rendered a newline. Neither attempt was counted as a cart defect. The final cart run `run_011e13629ac0` passed all six mapped requirements, including the three approved cart submissions, reload persistence, the separate guest control and the empty shopper cart after removal. Both browser contexts closed. This is UI evidence of session cart removal. No direct database cleanup claim is made.

Auth/DB used the live model for the published customer sign-in and the incorrect-password control. Database activity was unavailable. API Explorer chose the first check in the public API project and then ran all five required GET checks. Diagnosis recorded deterministic verdicts and ran eligible rechecks, with no model decision when the choice was forced. [Published evaluator answer key](https://github.com/KunalPS98/qa-playground/blob/main/BUGS.md)

Raw run evidence is under `work/playground-v2-runs/<run-id>`. The table keeps the most recent conclusive result per requirement across attempts. Separate unavailable checks are listed in the review matrix.
