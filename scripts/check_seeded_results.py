"""CI gate: confirm deliberately defective sample fails only the checks we designed."""
import json
from pathlib import Path

data = json.loads((Path(__file__).resolve().parents[1] / "reports/seeded-defects/summary.json").read_text())
assert data["requests"] == 30 and data["request_errors"] == 0
assert data["assertions"] == 90 and data["assertions_failed"] == 3
assert {f["request"].split(" | ")[0] for f in data["failures"]} == {"API-05", "API-29", "API-30"}
assert {r["check"].split()[0] for r in data["database_checks"] if not r["passed"]} == {"DB-04"}
assert len(data["database_checks"]) == 6
assert data["newman_exit_code"] == data["database_exit_code"] == 1
print("Seeded defect profile detected precisely the expected failures.")
