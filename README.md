# E-commerce API Testing Portfolio

A reproducible QA portfolio project for testing the REST API of a small online shop. It demonstrates test design, functional API testing, negative and boundary testing, database validation, defect reporting, regression testing and CI.

> This is a local learning project with synthetic products, credentials and a deliberately defect-seeded test environment. It is not a live store or a production security assessment.

## Test execution results

| Metric | Baseline | Deliberately seeded defects |
| --- | ---: | ---: |
| API test cases / requests | 30 | 30 |
| Passing API cases | 30 | 27 |
| Failed API cases | 0 | 3 |
| Passing API assertions | 90 / 90 | 87 / 90 |
| Passing SQL checks | 6 / 6 | 5 / 6 |
| Distinct known defects observed | 0 | 2 |

Results are from actual local Newman and SQLite executions. See [test summary](reports/test-summary.md), [baseline evidence](reports/baseline/summary.json) and [seeded-defect evidence](reports/seeded-defects/summary.json).

## Coverage

| Feature | What is tested |
| --- | --- |
| Authentication | Valid and invalid login, malformed input, protected endpoints |
| Product catalog | Product list, case-insensitive search, empty results, detail and missing IDs |
| Cart | Valid updates, zero and negative quantities, fractional values, stock boundaries, unchanged state after invalid requests |
| Checkout | Empty cart, authentication, correct order total, stock changes, cart clearing and repeat submission |
| Orders | Order details, line items, missing order and authorization |
| Database | SQL checks for persisted order, line items, totals, stock, cleared cart and orphaned records |

## Tools

- **Postman** — request collection and JavaScript assertions
- **Newman** — repeatable command-line API testing and JUnit result export
- **SQL / SQLite** — database verification without an external database service
- **Python 3** — isolated demo API and execution scripts
- **GitHub Actions** — automated baseline regression and defect-detection checks

## Repository structure

| Path | Purpose |
| --- | --- |
| `docs/requirements.md` | Business rules, API contract and test data |
| `docs/test-plan.md` | Scope, risks, approach and acceptance criteria |
| `docs/test-cases.csv` | 30 traceable test cases (opens in Excel) |
| `docs/bug-reports.md` | Two reproducible seeded defects with expected and actual results |
| `postman/` | Importable collection and local environment |
| `sql/validate.sql` | Six data integrity checks |
| `scripts/` | Collection generator, execution and validation scripts |
| `demo_api/` | Repeatable local system under test |
| `reports/` | Actual Newman JUnit, SQL and summary evidence |
| `.github/workflows/` | CI pipeline |

## Run the automated tests

Prerequisites: Python 3.10+ and Node.js 20+ with npm. No database server or API credentials required.

```bash
npm ci
npm test
```

The runner creates a fresh local SQLite database, starts the API on port 8080, runs the collection, validates database state and stops the server. Reports are saved under `reports/baseline/`. If port 8080 is occupied:

```bash
python scripts/run_suite.py --port 8081
```

To exercise the same collection against two deliberately introduced defects:

```bash
npm run test:defects
```

An exit code of 1 is expected in this profile. Review the failed assertions and SQL evidence under `reports/seeded-defects/`. Run the baseline again to verify the expected behavior. The profile switch demonstrates repeatable detection and retesting; it is not a claim that production bugs were fixed.

## Run manually in Postman

1. Start the clean local API: `python demo_api/server.py --db .run/manual.sqlite`.
2. Import `postman/ecommerce.collection.json` and `postman/local.environment.json`.
3. Select **Local E-commerce Demo**.
4. Run the entire collection in order. The login response populates the token; checkout captures the order ID.
5. Validate persisted data with `python scripts/validate_db.py .run/manual.sqlite reports/manual-sql.json`.
6. Stop the API with Ctrl+C and restart before rerunning the full collection. **Starting the demo resets its database** — never point it at a real database.

## Limitations

This intentionally small single-user demo uses a fixture token, local HTTP and seeded data; it does not cover real authentication security, concurrency, payments, UI, load or browser compatibility. It uses SQLite rather than PostgreSQL and documents synthetic defects explicitly.

