
import hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-R2-20261106-1105")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R2")
R1RUN = ROOT / "ref-r1/run2"
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
# deliver the unchanged R1 CLI harness scripts plus this round's env (absolute paths)
sdir = DELIVERY / "scripts"
sdir.mkdir(parents=True, exist_ok=True)
for name in ["run_schema_cli.py", "cli-hook.mjs"]:
    shutil.copyfile(R1RUN / "scripts" / name, sdir / name)
runtime_check = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/schema-nine-fix/runtime-check.mjs")
assert runtime_check.is_file()
envmeta = {"engine": str(ROOT / "root/runtime/pi-apk"), "root": str(ROOT / "root"), "sourceRuntimeCheck": str(runtime_check)}
(sdir / "schema-cli-env.json").write_text(json.dumps(envmeta, indent=2), encoding="utf-8")
checks = DELIVERY / "checks"
checks.mkdir(parents=True, exist_ok=True)
argv = [sys.executable, str(sdir / "run_schema_cli.py")]
r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=600)
(checks / "logs/schema-cli-11.stdout.txt").write_text(r.stdout, encoding="utf-8")
(checks / "logs/schema-cli-11.stderr.txt").write_text(r.stderr, encoding="utf-8")
result = checks / "SCHEMA-MAIN-CLI-rebuilt.json"
assert r.returncode == 0 and result.is_file(), (r.returncode, r.stdout[-2000:], r.stderr[-2000:])
data = json.loads(result.read_text(encoding="utf-8"))
assert data["allPass"] is True and data["exit"] == 0 and len(data["cases"]) == 11
record = {"classification": "FACT", "generatedAt": now(), "argv": argv, "cwd": str(ROOT), "exit": r.returncode,
          "env": envmeta, "engineCliSha256": sh(ROOT / "root/runtime/pi-apk/dist/bundle/cli.js"),
          "runtimeCheckSha256": sh(runtime_check), "result": "checks/SCHEMA-MAIN-CLI-rebuilt.json",
          "resultSha256": sh(result), "allPass": data["allPass"], "cases": len(data["cases"]), "fauxCalls": data["fauxState"]["calls"],
          "stdout": "checks/logs/schema-cli-11.stdout.txt", "stdoutSha256": sh(checks / "logs/schema-cli-11.stdout.txt"),
          "stderr": "checks/logs/schema-cli-11.stderr.txt", "stderrSha256": sh(checks / "logs/schema-cli-11.stderr.txt"),
          "note": "Rebuilt patched R2 dist/bundle/cli.js JSONL RPC entry; eleven fixed cases with unchanged expectations; local faux provider and network-denying hook; no real model/credentials/device."}
(checks / "SCHEMA-MAIN-CLI-R2.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
with open(ROOT / "ops.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"at": now(), "phase": "schema-cli-11-cases-r2", "argv": argv, "cwd": str(ROOT), "exit": r.returncode,
                        "logs": [{"path": "checks/SCHEMA-MAIN-CLI-rebuilt.json", "sha256": sh(result)},
                                 {"path": "checks/SCHEMA-MAIN-CLI-R2.json", "sha256": sh(checks / "SCHEMA-MAIN-CLI-R2.json")}],
                        "note": "11 fixed schema CLI cases on the R2 rebuilt patched bundle; allPass true; same fixed expectations."}, ensure_ascii=False) + "\n")
print(json.dumps({"cli11": "PASS", "allPass": data["allPass"], "cases": len(data["cases"]), "fauxCalls": data["fauxState"]["calls"],
                  "cliSha256": record["engineCliSha256"]}, indent=2))
