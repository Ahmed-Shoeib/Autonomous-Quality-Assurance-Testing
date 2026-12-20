# Phase E public-site generalization

> This report records the SauceDemo rehearsal. The [approved evaluation scope](../chatprompt/evaluation-scope-decision.md) defines a separate 45-slot Practice Test Automation cohort. The historical SauceDemo attempts retain their original results and do not fill those slots.

## Target selection

SauceDemo is the Sauce Labs desktop sample application. Its Selenium examples publish a demo login and expect the inventory page after successful sign-in. The demo storefront also exposes product details, an add/remove cart and a session-local reset. This permits authentication and reversible state changes without placing an order or using personal data. A read-only Chromium visit returned HTTP 200 and exposed username, password and login controls. [Sauce Labs sample app](https://github.com/saucelabs/sample-app-web) · [Official login demonstration](https://docs.saucelabs.com/web-apps/automated-testing/selenium/sample-scripts/) · [Published cart practice cases](https://github.com/pragatikul/sauce-labs)

| Other target reviewed | Fit |
| --- | --- |
| Practice Test Automation | The site publishes a student login and successful/unsuccessful cases, plus a separate table for filters and sorting without an account. It is a candidate for a separate form or dynamic-table rehearsal. [Practice login](https://practicetestautomation.com/practice-test-login/) · [Dynamic table](https://practicetestautomation.com/practice-test-table/) |
| Practice Software Testing Toolshop | The training storefront declares that purpose and publishes an API specification on a different origin. It would need a separate review of request origins and authorized access before use by this runner. [Demo storefront](https://v2.practicesoftwaretesting.com/) · [API documentation](https://api-v2.practicesoftwaretesting.com/api/documentation) |

This checkout accepts a reviewed URL and objective, explicit observable outcomes, synthetic input aliases, and optional named browser credentials. Browser actions use current controls and same-origin requests, with one approved POST for a submit action. The assertions compare visible text, URL or title and can use a separate readiness gate. Configured same-origin API and read-only PostgreSQL checks exist in the project. This public exercise uses neither capability because no authorized API profile or database connection was established.

## Inputs and planning

| Input | Reviewed value |
| --- | --- |
| Entry point | `https://www.saucedemo.com/`, fresh Chromium context for each attempt |
| Account | The published `standard_user` demo account and shared password from the official page. Local aliases `QA_BROWSER_SAUCE_USER` and `QA_BROWSER_SAUCE_PASSWORD` supplied the credential values. [Sauce Labs login example](https://docs.saucelabs.com/web-apps/automated-testing/selenium/sample-scripts/) |
| Login objective | Sign in normally and verify the exact inventory URL `https://www.saucedemo.com/inventory.html`. |
| Cart objective | Add only the sample Sauce Labs Backpack, verify it appears on Your Cart, confirm it remains after a browser reload, then remove it and verify the empty cart. |
| Other data and access | The catalogue item is the synthetic input. No checkout, purchase, personal details, registration, API/database profile or source profile was part of either plan. |

Both objectives were drafted with the live provider using `qa_poc.cli plan-browser`. Saved drafts and trace JSON were preserved. Review deduplicated actions, tied cart assertions to `/cart.html`, replaced prose with literal UI evidence, chained the steps, and required an actual reload trace before accepting persistence. The initial empty-cart matcher used the transition from the Description header directly to Continue Shopping. `qa_poc.cli run-browser --approve` selected the browser actions through the same live provider. The researcher browser only performed read-only suitability checks.

Raw requests, drafts, reviewed plans, credential alias mapping, planner traces, console logs and per-run reports are saved in ignored `.local/phase-e-public-saucedemo/`. Individual run folders include settings, browser observations and cleanup reports, with provider/tool traces where the run reached those stages.

## Results and classification

| Attempt | Assertions | Linked model calls | Recorded model tokens | Interpretation |
| --- | --- | ---: | ---: | --- |
| Initial login `run_e597d9127669` | 1 passed | 4/4 | 5,489 | The agent filled normal login controls, submitted and observed the exact inventory URL. |
| Initial cart `run_d5646bf7f3b7` | 4 blocked | 0 | 0 | Browser navigation timed out before the first model action. No application verdict was possible. |
| Unchanged cart retry `run_045af49e85db` | 4 blocked | 0 | 0 | The same initial navigation failure repeated. Both reports remain preserved. |
| Cart after navigation fix `run_6296cc079e97` | 4 passed | 11/11 | 17,522 | The agent logged in, added the backpack, verified it in the cart, reloaded, and removed it. Seven HTTP 429 responses and one HTTP 400 tool-generation rejection were recovered under the configured retry policy. |

For the cart pass, action `action_0007` observed a single backpack in Your Cart. The trace recorded a successful reload at `action_0008`, before the next snapshot again showed the backpack. The agent clicked Remove at `action_0010` and the final `action_0011` snapshot showed the empty cart without the product or its Remove control. No captured URL entered checkout. The independent comparison of saved browser snapshots and ordered action traces is in `independent-evidence-summary.json`, beside the logs. Browser context closure passed for every attempt. Successful cart cleanup was verified at the UI. The generic report recorded no submission POST and did not verify removal of a server-side record or session revocation.

The two blocked attempts exposed a runner limitation. Initial page navigation and same-origin resource reads shared a four-second timeout with individual UI actions. The follow-up permits up to 12 seconds for navigation and GET/HEAD while keeping the global deadline and four-second POST/action bound. Separate read-only observations succeeded in 2.01 and 1.79 seconds, consistent with varying navigation timing. A controlled local 4.2-second page response now passes. The post-fix cart execution kept the reviewed plan and provider settings. No application defect was demonstrated.

The provider was Groq `qwen/qwen3.8-27b` with reasoning effort `none`, three retry attempts after a failure, at most 60 seconds for a retry wait, zero SDK retries, 600 seconds per run, 60 actions, and a 60,000 model-token budget. Planning consumed 1,160 tokens for login and 1,514 for cart. Execution usage above is the runner's recorded input-plus-output total and does not estimate the cost of rejected requests. The Chromium and scoring regression check `QA_INTEGRATION=1 python -m pytest -q tests/test_phase_c.py tests/test_experiments.py` passed all 14 tests after the change.

The later dashboard attempt `run_26cc2c08d1d5` stopped with a browser timeout before any model action. The four checks were blocked, the opened browser context closed, and no submission was observed. Initial browser navigation now retries once after a timeout within the same run deadline. The dashboard records the retry and explains when both attempts time out. The browser action, submission and provider limits are unchanged.

Dashboard rerun `run_d4e04f2f0cb3` recorded the initial timeout, recovered on the retry, and passed live login, add-to-cart and reload persistence. Groq returned six HTTP 429s and two tool-generation HTTP 400s. The final remove-and-empty step was blocked when the provider retry count was exhausted. The isolated Chromium context closed. Cart removal and server-session revocation remained unverified for this attempt. The same integration regression passed 14 checks on rerun. The first pass of that regression had one unrelated form fixture exceed its 30-second overall deadline.

## Final evaluation treatment

Use this as a separate, low-volume external-host smoke cohort with published expected UI behavior. Keep the setup blocks and post-fix verification in the record. It demonstrates generic live login, reversible cart interaction and reload persistence. It does not establish seeded defect recall, sustained provider capacity, API/database verification, or performance under a frozen and independently reset deployment. Keep the independent portal, private variants and truth, access signoff, and the original controlled campaign unchanged. Rebuild and verify the runner candidate with the new read-only timeout before a future seal.
