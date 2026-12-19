# Defect Reports — Seeded QA Practice

The following defects were deliberately inserted into the local demo API, then reproduced by running the real automated suite. Both are absent in baseline mode. These are synthetic training findings, not issues reported against a real business.

## BUG-001 — Product search is case-sensitive

| Field | Details |
| --- | --- |
| Requirement | R02 |
| Test case | API-05 |
| Severity / Priority | Major / High |
| Status | Reproduced in seeded mode; baseline comparison passed |
| Environment | Local demo, seeded-defect mode |

**Steps to reproduce**

1. Start the demo API with `--seed-defects`.
2. Send GET /products?q=keyboard.
3. Inspect HTTP status and response items.

**Expected:** HTTP 200; items include product 101 (Mechanical Keyboard).

**Actual:** HTTP 200; empty items array. Newman assertion: `expected [] to deeply equal [ 101 ]`.

**Impact:** Shoppers may fail to find a matching product when search capitalization differs.

**Evidence:** [Seeded Newman JUnit](../reports/seeded-defects/junit.xml), [seeded summary](../reports/seeded-defects/summary.json). In baseline mode API-05 passed.

## BUG-002 — Successful checkout does not update stock

| Field | Details |
| --- | --- |
| Requirement | R04 |
| Test cases | API-29, API-30, DB-04 |
| Severity / Priority | Critical / High |
| Status | Reproduced in seeded mode; baseline comparison passed |
| Environment | Local demo, seeded-defect mode |

**Steps to reproduce**

1. Start the seeded-defect API with a fresh fixture.
2. Log in and set product 101 quantity to 3 and product 102 quantity to 1.
3. POST /checkout and confirm HTTP 201.
4. GET /products/101 and /products/102; run SQL stock check DB-04.

**Expected:** Stock of both purchased products becomes 2; DB-04 passes.

**Actual:** Keyboard stock remains 5, mouse stock remains 3. Both API assertions and DB-04 fail.

**Impact:** Incorrect inventory can permit excess orders and create divergence between order and stock records.

**Evidence:** [API assertion results](../reports/seeded-defects/junit.xml), [SQL output](../reports/seeded-defects/sql.json). In baseline mode API-29, API-30 and DB-04 passed.
