# Phase D progress

## Delivered

| Task | Implementation and verification |
| --- | --- |
| D1 | An operator-reviewed profile drives origin-relative REST GETs and can require a declared GET in an OpenAPI document. Status and selected JSON values are recorded as evidence. Catalog uses an integer ID and nested count. Dispatch uses a string ticket and nested route region. |
| D2 | The PostgreSQL verifier uses a separate configured database role with default read-only transactions and per-check read-only transactions. Reviewed schema, table, key and field identifiers are validated and values are bound. Catalog and dispatch use different key types and persisted fields. The integration test verifies that the read-only connection rejects writes. |
| D3 | Browser, API and database checks use typed comparisons. Reports distinguish predicate failures, blocked dependencies and insufficient evidence. Missing fields are inconclusive. Cross-layer checks can use the exact run-owned entity returned by configured lookup. |
| D4 | Supported actions record observed control descriptors and approved aliases, then replay in fresh browser contexts. Replay reports an exact reproduced mismatch, a different observation, or an inconclusive result. API and database failures can repeat their approved reads. Replay was exercised on catalog, dispatch and library. A committed submission is never resent by replay. |
| D5 | Read-only source inspection checks the approved manifest hash against the deployed version endpoint, then verifies the selected source file hash. A reviewed source hint can be cited as a likely location only after reproduced behavior. Catalog and dispatch produce evidence-backed findings. Unit checks cover version mismatch and source drift. |
| D6 | Configured business tracking injects a run marker into an approved input alias, records requests to the configured business path and reconciles through an exact marker lookup. Cleanup rechecks the returned identity and marker before conditional removal, then verifies absence. The tests preserve unrelated records and reconcile a committed POST whose confirmation was lost without submitting again. |

The generic path remains browser-only when no profile is passed. The task adapter and historical report structure are preserved. Finishing a local browser session and revoking a server session remain separate. The historical Studio run still has unverified server-side revocation and unresolved application-data status. Its login POST provides evidence of session activity and does not establish that it created a business record.

## Configure and run

From the repository root, add the reviewed profile to the existing approved browser command.

~~~powershell
.\.venv\Scripts\python -m qa_poc.cli run-browser .local/plan.json --approve --verification .local/verification.json
~~~

A profile is optional and local. The operator supplies the configuration independently of the model. Use environment variable names for secrets. For example, `QA_READONLY_DATABASE_URL` can point to a dedicated verifier role and `QA_STAGING_API_TOKEN` can hold a bearer token. The profile contains the names only.

~~~json
{
  "api_token_env": "QA_STAGING_API_TOKEN",
  "database_url_env": "QA_READONLY_DATABASE_URL",
  "openapi_path": "/openapi.json",
  "replay_failures": true,
  "resources": {
    "submit_path": "/reservations",
    "marker_alias": "test_reference",
    "lookup_path": "/reservations/lookup",
    "lookup_parameter": "reference",
    "items": ["records"],
    "id_field": "id",
    "owner_field": "reference",
    "item_path": "/reservations/{id}",
    "remove": true
  },
  "checks": [
    {
      "id": "api_quantity",
      "layer": "api",
      "path": "/reservations/{id}",
      "item": true,
      "status": 200,
      "field": ["details", "quantity"],
      "expected": 1,
      "depends_on": ["reserve"]
    },
    {
      "id": "stored_quantity",
      "layer": "database",
      "schema_name": "public",
      "table": "reservations",
      "key_column": "id",
      "column": "quantity",
      "expected": 1,
      "depends_on": ["api_quantity"]
    }
  ]
}
~~~

The example assumes a previously approved browser step named `reserve`. Its form accepts the `test_reference` alias and persists it as an ownership marker. If `item` is true or a database key is omitted, the check requires exactly one confirmed run-owned entity. Supply `key` for an explicit stationary test row. JSON field paths can use object keys and array indices. Omit `api_token_env` for an API that needs no bearer token. Cleanup is opt-in. The endpoint must atomically enforce the supplied strong `If-Match` precondition and return 404 for an absent entity. Without ownership proof or an unambiguous result, the runner records unresolved cleanup. It never retries DELETE after an uncertain response. It verifies through a fresh GET.

For source diagnosis add `source` with the local `root`, deployment `version_path`, reviewed `manifest_sha256`, and a `hints` mapping from check ID to source inventory name. The root contains `source-manifest.json` with a `version` and a `files` object. Each named file entry supplies a repository-relative `path`, file SHA-256 and a short case-sensitive `literal` that identifies one line. The deployment returns the exact `version` and `manifest_sha256`. Source is bounded and only read when the failure reproduces. Finding the hint supports a likely location, with causation left unconfirmed.

## Evidence

- The [live dispatch run](../runs/run_a4e91da8f282/report.md) used Groq `qwen/qwen3.8-27b`. Three provider retries were allowed, with a 60-second wait cap, no SDK retries, 600 seconds and 60,000 model tokens. All seven model call IDs matched execution events. Two HTTP 400 tool-generation rejections were retried. The created-record UI, API region and PostgreSQL region passed. The injected service display failure reproduced after one recorded link click in a fresh browser context, with matching source evidence. A deliberately absent API field remained inconclusive. The fixture observed one POST, one conditional DELETE, an absent run-owned row and a preserved unrelated row. This run predates the additional deterministic action labels and tracking log added during final verification.
- The original test attempt ran before Git was restored to PATH and the local PostgreSQL cluster was restarted. Those failures were environment failures. The focused run after startup passed with real Chromium and PostgreSQL.
- Recorded distinction: the cross-layer checks, exact verdicts, replay, source checks and business cleanup are deterministic. The browser actions in the dispatch run used the live model. The scripted fixture tests use real applications and browser interactions without provider calls.

The final integration-enabled suite passed **61 tests**. The catalog and dispatch deterministic reports [`run_e9e2a0df42c7`](../.local/phase-d-final/test_independent_api_db_source0/run_e9e2a0df42c7/report.md) and [`run_a3c0183e348c`](../.local/phase-d-final/test_independent_api_db_source1/run_a3c0183e348c/report.md) preserve passing UI/API/DB checks, deliberate mismatches, the missing-field outcome, reproduced findings, matched source and verified business cleanup. The separate [three-build task comparison](../runs/evaluation_ee3b8e3680/comparison.json) completed with cleanup PASS on all builds. Clean passed nine checks, visibility found its two expected failures, and ownership found its one expected failure. `pip check` and `git diff --check` passed.

Phase D is **checkpoint-complete**. Phase E is planned and has not begun.

## Limits

API checks cover reviewed same-origin GET routes and selected fields. Optional OpenAPI checks confirm the configured GET exists. General OpenAPI schema validation, arbitrary endpoint discovery and generic API mutations are outside this profile. Replay covers a bounded number of functional failures, starts in fresh contexts, and leaves authenticated or mutation-dependent browser replay inconclusive. Replay only confirms the same observed mismatch. PostgreSQL is the verified database backend. The business marker and conditional endpoint are target-provided contracts. Browser shutdown does not verify revocation of server sessions. An interrupted process that never reaches its cleanup handler requires later operator reconciliation.

## Original D1-D6 acceptance reconciliation

| ID | Verified at the checkpoint | Deferred, bounded or unverified |
| --- | --- | --- |
| D1 | Reviewed configuration drove same-origin REST GETs across catalog and dispatch. The two profiles resolved different response schemas, statuses, nested fields and discovered entity IDs. Optional OpenAPI confirmed the configured GET existed. | General endpoint discovery, full OpenAPI request or response schema conformance and generic API writes are deferred capabilities. The run-owned cleanup request is a separate, constrained operation. |
| D2 | Declarative key/field mappings checked two unrelated PostgreSQL data models. Dedicated verifier access, parameterized values and an attempted write rejection were exercised. | Verified scope is PostgreSQL and individual row/column checks. Other engines and arbitrary relationships, queries or multirow comparisons are outside it. |
| D3 | Deterministic browser, API and stored-value comparisons produced PASS, FAIL, BLOCKED and INCONCLUSIVE with evidence or an explicit reason. The dispatch live model chose browser actions; the cross-layer verdicts were not model judgments. | Generic comparison is limited to supported observation shapes and comparators. Broader field/state, arbitrary compound checks and measured benchmark-wide coverage remain unverified. |
| D4 | Captured actions replayed in fresh browser contexts on catalog, dispatch and library seeded display failures. API/DB reads were repeated. The suite exercised reproduced and inconclusive outcomes and proved committed submits were not duplicated. | Authenticated or mutation-dependent generic browser replay is intentionally inconclusive. Replay is inline and bounded; loading an exported trace into a separate run is deferred. The non-reproduced branch is implemented without dedicated checkpoint fixture evidence. |
| D5 | Two fixtures produced source-supported likely locations from explicitly reviewed hints after reproduction, with deployment/manifest matching and verified file hashes. Version mismatch and changed-source rejection were exercised. | Blind source localization and independent causal verification are unverified. Source evidence supports a candidate location; establishing cause requires evaluator-owned ground truth or a controlled isolation experiment. |
| D6 | Configured marker lookup, ownership recheck, conditional deletion and confirmed absence were exercised across both data models. Unrelated records survived. A committed write with lost confirmation was reconciled without resubmission. | Generic server-session revocation, unmarked or ambiguously owned mutations, and automatic recovery after a forced process stop remain unresolved or deferred. Studio's login POST does not identify a business record. The original Studio report remains unchanged. |

These limits define Phase E's coverage and reporting obligations. They are not evidence that deferred features are already implemented. See the [Phase E execution plan](../chatprompt/phase-e-execution.md).
