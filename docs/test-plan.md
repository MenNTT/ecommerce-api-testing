# Test Plan — E-commerce API

## Objective

Verify functional API behavior, error handling and database consistency for a local e-commerce order lifecycle. Identify reproducible defects and prove regression checks detect them.

## Scope

In scope: login, product listing/search/details, cart updates, checkout, order retrieval, data integrity and regression execution. Out of scope: UI, browser automation, payments, shipping, performance, concurrent shoppers, real infrastructure and production security.

## Approach

- Requirements-based test design (R01–R05) with test IDs API-01–API-30.
- Equivalence partitioning: valid and invalid login, existing and missing IDs, valid and invalid quantity data.
- Boundary value analysis: stock limit 5 and adjacent quantity 6, quantity 0 and 1 (on second product), out-of-stock item.
- End-to-end sequence: log in → browse → cart → checkout → order → inventory.
- API assertions: expected HTTP status, JSON content type and key business values.
- Database validation: DB-01–DB-06 independently query the final SQLite state.
- Negative requests are followed by state checks to detect unintended mutations.
- Run baseline and deliberately seeded-defect profiles from identical fixtures.

## Risk-based priorities

| Risk | Priority | Relevant tests |
| --- | --- | --- |
| Incorrect order value or stock | High | API-19–30; DB-02–04 |
| Unauthorized access | High | API-02, 09, 22, 28 |
| Invalid data changes cart/order | High | API-11–18, 25; DB-01, 05 |
| Search/catalog behavior | High / Medium | API-04–08 |

## Entry and exit criteria

Entry: clean seeded DB, reachable local API, all test cases and expected outcomes reviewed, dependencies installed.

Exit for baseline: all 30 cases executed, all 90 assertions pass, all six SQL checks pass, no unexpected errors. For seeded-defect demonstration: API-05, API-29, API-30 and DB-04 fail as designed; all other checks pass. Any other failure requires investigation.

## Defect management

Record test ID, profile, reproducible steps, expected and actual behavior, severity, priority and evidence. The intentionally inserted defects are not real production findings. Use the baseline profile for retest comparison. No claim of developer-side bug closure is inferred.

## Deliverables

Requirements, test plan, test cases, collection/environment, SQL validations, defect reports, JUnit results, test summary and automated runner.
