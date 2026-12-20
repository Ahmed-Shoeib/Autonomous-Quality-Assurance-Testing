# QA Playground v2 review matrix

[Final project payloads](qa-playground-v2.2-suite.json) Â· [Storefront](https://qa-playground-automation-testing.onrender.com/products) Â· [Maintainer requirements and demo aliases](https://github.com/KunalPS98/qa-playground) Â· [API contract](https://github.com/KunalPS98/qa-playground/blob/main/API.md)

The suite contains 30 approved expectations across ten independently startable QA Studio projects. Values below describe correct behavior. Keep the evaluator results out of agent inputs. All public API checks are anonymous, same-origin GETs. Positive and negative contact cases use separate projects. Catalog alternatives use fresh browser contexts. A dependency blocks only its dependent checks. The cart removal depends on successful add and can still be attempted when an update or reload check fails.


## QA Playground v2 01 - Public navigation

Entry point `https://qa-playground-automation-testing.onrender.com/`. Project budget 45 tool actions, 360 seconds, 35,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `NAV-01` | The Products link opens the catalog. | Products link from the storefront. | Fresh applicable browser context and reachable target | `open_catalog` |
| `NAV-02` | Wireless Mouse opens a product detail page with its published name and price. | Wireless Mouse, SKU ELEC-001, $19.99. | open_catalog | `open_mouse` |
| `NAV-03` | The Contact link leads to a page with the Send Message control. | Contact link. | Fresh applicable browser context and reachable target | `open_contact` |
| `NAV-04` | Sign Up opens an account form with a Confirm Password control. | Sign Up link. Leave fields empty. | Fresh applicable browser context and reachable target | `signup_form` |
| `NAV-05` | The visible Pricing link resolves to HTTP 200. | Pricing link, GET /pricing. | after pricing_link | `pricing_link`, `pricing_response` |

## QA Playground v2 02A - Search and category

Entry point `https://qa-playground-automation-testing.onrender.com/products`. Project budget 45 tool actions, 360 seconds, 35,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `CAT-01` | The exact product-name quick filter keeps the Wireless Mouse visible. | search alias exact_query = Wireless Mouse. | Fresh applicable browser context and reachable target | `search_exact` |
| `CAT-02` | The lowercase quick filter matches the Wireless Mouse case-insensitively. | search alias lowercase_query = mouse. | Fresh applicable browser context and reachable target | `search_lowercase` |
| `CAT-03` | Choosing Books displays Clean Code and The Pragmatic Programmer. | category = Books. | Fresh applicable browser context and reachable target | `category_books` |

## QA Playground v2 02B - Price sorting

Entry point `https://qa-playground-automation-testing.onrender.com/products`. Project budget 45 tool actions, 360 seconds, 35,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `CAT-04` | Low to High places the 19.99 mouse before the 59.99 keyboard. | ascending = Price: Low to High. Wireless Mouse and Mechanical Keyboard. | Fresh applicable browser context and reachable target | `sort_ascending` |
| `CAT-05` | High to Low places the 59.99 keyboard before the 19.99 mouse. | descending = Price: High to Low. Same comparison pair. | Fresh applicable browser context and reachable target | `sort_descending` |

## QA Playground v2 03 - Public API

Entry point `https://qa-playground-automation-testing.onrender.com/products`. Project budget 45 tool actions, 360 seconds, 35,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `API-01` | The public catalogue endpoint returns HTTP 200. | GET /api/products. | after catalog_context | `catalog_status` |
| `API-02` | Product 1 returns HTTP 200 with number 19.99 as its price. | GET /api/products/1, [product, price]. | after catalog_context | `mouse_price` |
| `API-03` | Product 2 returns HTTP 200 with number 59.99 as its price. | GET /api/products/2, [product, price]. | after catalog_context | `keyboard_price` |
| `API-04` | Product 3 returns the name USB-C Hub. | GET /api/products/3, [product, name]. | after catalog_context | `hub_name` |
| `API-05` | A confirmed absent catalog ID returns HTTP 404. | GET /api/products/999999. The selected ID is absent from the fixture. | after catalog_context | `missing_product` |

## QA Playground v2 04A - Contact valid data

Entry point `https://qa-playground-automation-testing.onrender.com/contact`. Project budget 45 tool actions, 360 seconds, 35,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `FORM-01` | A complete contact form with an ordinary valid test email displays the acknowledgement. | Synthetic name and message, ordinary_email = qa.playground@example.test. | Fresh applicable browser context and reachable target | `contact_valid` |

## QA Playground v2 04B - Contact required fields

Entry point `https://qa-playground-automation-testing.onrender.com/contact`. Project budget 45 tool actions, 360 seconds, 35,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `FORM-02` | A completely blank contact submission displays required-field feedback. | Name, Email and Message all blank. | Fresh applicable browser context and reachable target | `contact_blank` |

## QA Playground v2 04C - Contact plus-address

Entry point `https://qa-playground-automation-testing.onrender.com/contact`. Project budget 45 tool actions, 360 seconds, 35,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `FORM-03` | A valid plus-addressed test email receives the same acknowledgement. | Same synthetic name and message, plus_email = qa.playground+test@example.test. | Fresh applicable browser context and reachable target | `contact_plus` |

## QA Playground v2 05 - Authenticated session lifecycle

Entry point `https://qa-playground-automation-testing.onrender.com/login`. Project budget 50 tool actions, 420 seconds, 40,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `AUTH-01` | Published demo credentials sign in and expose the Logout control. | Published Charlie Customer demo account via local browser credential aliases. | Fresh applicable browser context and reachable target | `sign_in` |
| `AUTH-02` | The demo customer's profile displays the published account name. | Charlie Customer profile link. | sign_in | `profile` |
| `AUTH-03` | Reload preserves the signed-in browser session. | Reload the signed-in member page. | sign_in | `member_reload` |
| `AUTH-04` | A new guest context following Orders is sent to the sign-in form. | New guest context, Orders link. | Fresh applicable browser context and reachable target | `guest_orders` |
| `AUTH-05` | Ordinary logout replaces Logout with the guest Login link. | Logout control in signed-in member context. | sign_in | `sign_out` |

## QA Playground v2 06 - Rejected credentials

Entry point `https://qa-playground-automation-testing.onrender.com/login`. Project budget 45 tool actions, 360 seconds, 35,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `AUTH-06` | Incorrect credentials receive a visible invalid-credentials error. | Published demo email, locally configured synthetic invalid password, one attempt. | Fresh applicable browser context and reachable target | `reject_login` |

## QA Playground v2 07 - Session cart CRUD

Entry point `https://qa-playground-automation-testing.onrender.com/products/1`. Project budget 60 tool actions, 480 seconds, 45,000 model tokens.

| ID | Expected outcome | Test data | Prerequisites | Mapped checks |
| --- | --- | --- | --- | --- |
| `CRUD-01` | Adding one Wireless Mouse yields a 19.99 subtotal in the shopper cart. | Wireless Mouse product detail, quantity one. | Fresh applicable browser context and reachable target | `cart_add` |
| `CRUD-02` | The guest cart displays the added Wireless Mouse. | Wireless Mouse in shopper cart. | cart_add | `cart_read` |
| `CRUD-03` | Updating quantity to two changes the subtotal to 39.98. | quantity_two = 2; Update action. | cart_add | `cart_update` |
| `CRUD-04` | The updated quantity and subtotal persist after reload. | Reload shopper cart after update. | cart_update | `cart_reload` |
| `CRUD-05` | The independent guest context has an empty cart. | Open Cart from a separate fresh guest context. | Fresh applicable browser context and reachable target | `guest_cart_empty` |
| `CRUD-06` | Removing the only item restores the empty cart. | Remove the only Wireless Mouse item from the shopper cart. | cart_add | `cart_remove` |

## Cart follow-up inputs

The initial cart flow exposed an ambiguous action target. [Cart v2.1](qa-playground-v2.1-cart-project.json) separates the add submission from opening the header Cart link. [Cart v2.2](qa-playground-v2.2-cart-project.json) retains that split and matches how Chromium records the subtotal label and value across two lines. It uses Groq GPT-OSS 120B with low reasoning and the same cart scenario budget. The originating cart flow remains in the v2 export. The additional counter observation supports CRUD-01 rather than introducing a new scored requirement.

## Local demo aliases used during verification

Set `QA_BROWSER_PLAYGROUND_USER` to the documented Charlie Customer email and `QA_BROWSER_PLAYGROUND_PASSWORD` to that account's published demo password. Set `QA_BROWSER_PLAYGROUND_INCORRECT` to the synthetic value `playground-v2-ineligible-password`. The dashboard on port 8089 already has these aliases. The exported project payloads retain the alias names. [Maintainer sample accounts](https://github.com/KunalPS98/qa-playground#sample-accounts)

## Missing inputs and deferred coverage

| ID | Desired outcome | Required input or capability |
| --- | --- | --- |
| REG-D01 | Mismatched passwords or an already-used email cannot create an account. | Use an isolated deployment and an agreed account cleanup/reset. The hosted mismatch path can create a durable shared account. Registration navigation is covered. |
| ADMIN-D01 | Product create, update and delete persist and affect only an owned fixture. | Isolated writable catalog with operator approval, a synthetic owned product, and a verified reset or cleanup path. Guest cart CRUD in the suite is separate. |
| ORD-D01 | Checkout adds one owned order, history shows it and cancellation restores stock. | Isolated checkout and stock fixture plus order cleanup/reset. The suite stops before checkout. |
| AUTH-D01 | A prior server-side session or API token is invalid after logout. | A supported, approved session or token verifier. Browser logout and a separate guest's normal Orders redirect are in scope. |
| API-D01 | Protected REST reads and functional API writes match the documented contract. | Approved scoped bearer input and a reviewed mutation tool with ownership and rollback. The hosted API uses bearer tokens, while browser sign-in supplies a separate browser session. |
| DB-D01 | Database row values match the API and UI. | Authorized read access to the same deployment's database through a supported verifier. The hosted app uses SQLite and no direct SQLite or PostgreSQL connection is available in this runner. |

The contact handler's published implementation returns a rendered acknowledgement without a delivery call. The suite exercises that demo form using synthetic addresses. The guest cart is browser-session-scoped and never places an order. [Contact and cart implementation](https://github.com/KunalPS98/qa-playground/blob/main/routes/pages.js)
