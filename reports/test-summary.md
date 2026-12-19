# Test Execution Summary

**Execution date:** 2026-12-19  
**System under test:** Local Python demo e-commerce API with seeded SQLite database  
**Tools:** Newman 6.2.3, Python 3.12, SQL/SQLite  
**Run type:** Full ordered API collection and independent final-state database checks

| Metric | Baseline | Seeded-defect profile |
| --- | ---: | ---: |
| Executed cases | 30 | 30 |
| Passed cases | 30 (100%) | 27 (90%) |
| Failed cases | 0 | 3 |
| Assertions executed | 90 | 90 |
| Assertions passed | 90 | 87 |
| Failed assertions | 0 | 3 |
| Request execution errors | 0 | 0 |
| SQL checks passed | 6/6 | 5/6 |
| Newman exit code | 0 | 1 |
| SQL validator exit code | 0 | 1 |

### Failed checks

| Test ID | Expected | Observed | Defect |
| --- | --- | --- | --- |
| API-05 | Search returns product 101 | Empty array | BUG-001 |
| API-29 | Keyboard stock 2 | Stock 5 | BUG-002 |
| API-30 | Mouse stock 2 | Stock 3 | BUG-002 |
| DB-04 | Expected stocks 2, 2, 0 | SQL comparison failed | BUG-002 |

### Conclusion

Baseline met the documented exit criteria. The seeded profile failed exactly the four planned checks, demonstrating detection of two distinct synthetic defects through API and SQL checks. It is intentionally not a passing test run.

These results only apply to the local fixture, not a real e-commerce application. CI configuration is included but was not executed on GitHub during this local run.

### Evidence

- [Baseline JUnit](baseline/junit.xml), [SQL output](baseline/sql.json), [machine summary](baseline/summary.json)
- [Seeded JUnit](seeded-defects/junit.xml), [SQL output](seeded-defects/sql.json), [machine summary](seeded-defects/summary.json)
- [Defect reports](../docs/bug-reports.md)
