import argparse
import json
import sqlite3
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("database", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
sql = (Path(__file__).resolve().parents[1] / "sql" / "validate.sql").read_text()
with sqlite3.connect(args.database) as db:
    results = [{"check": name, "passed": bool(status)} for name, status in db.execute(sql)]
args.output.write_text(json.dumps(results, indent=2) + "\n")
for r in results:
    print(f"{'PASS' if r['passed'] else 'FAIL'} {r['check']}")
raise SystemExit(0 if all(r["passed"] for r in results) else 1)
