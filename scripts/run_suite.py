"""Start a clean disposable local test fixture, run Newman, validate SQLite and save evidence."""
import argparse
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--seed-defects", action="store_true")
parser.add_argument("--port", type=int, default=8080)
args = parser.parse_args()
mode = "seeded-defects" if args.seed_defects else "baseline"
out = root / "reports" / mode
out.mkdir(parents=True, exist_ok=True)
work = root / ".run"
work.mkdir(exist_ok=True)
db = work / (mode + ".sqlite")
base_url = f"http://127.0.0.1:{args.port}"
with socket.socket() as s:
    if s.connect_ex(("127.0.0.1", args.port)) == 0:
        raise SystemExit("Port is in use. Choose a different --port.")
with (out / "server.log").open("w") as log:
    cmd = [sys.executable, str(root / "demo_api/server.py"), "--port", str(args.port), "--db", str(db)]
    if args.seed_defects:
        cmd.append("--seed-defects")
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
    try:
        for _ in range(50):
            try:
                with urllib.request.urlopen(base_url + "/health", timeout=1) as r:
                    if r.status == 200:
                        break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Demo API failed to start")
        newman = root / "node_modules/.bin" / ("newman.cmd" if os.name == "nt" else "newman")
        if not newman.exists():
            raise SystemExit("Install dependencies using npm ci first.")
        result = subprocess.run([str(newman), "run", str(root / "postman/ecommerce.collection.json"),
            "-e", str(root / "postman/local.environment.json"),
            "--env-var", f"baseUrl={base_url}", "--reporters", "cli,json,junit",
            "--reporter-json-export", str(out / "newman.json"),
            "--reporter-junit-export", str(out / "junit.xml")], cwd=root)
        sql_result = subprocess.run([sys.executable, str(root / "scripts/validate_db.py"), str(db), str(out / "sql.json")])
        data = json.loads((out / "newman.json").read_text())
        stats = data["run"]["stats"]
        failures = [{"request": f["source"]["name"], "message": f["error"]["message"]} for f in data["run"]["failures"]]
        sql_results = json.loads((out / "sql.json").read_text())
        evidence = {"mode": mode, "requests": stats["requests"]["total"],
                    "request_errors": stats["requests"]["failed"], "assertions": stats["assertions"]["total"],
                    "assertions_failed": stats["assertions"]["failed"], "failures": failures, "database_checks": sql_results,
                    "newman_exit_code": result.returncode, "database_exit_code": sql_result.returncode}
        (out / "summary.json").write_text(json.dumps(evidence, indent=2) + "\n")
        # Raw Newman JSON includes verbose synthetic request data; retain JUnit, summary and logs for evidence.
        (out / "newman.json").unlink()
        raise SystemExit(0 if result.returncode == 0 and sql_result.returncode == 0 else 1)
    finally:
        proc.terminate()
        proc.wait()
