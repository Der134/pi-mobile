
from pathlib import Path
import hashlib, json, os, shutil, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
ops_path = ROOT / "ops.jsonl"
def log_op(phase, argv, cwd, exit_code, logs=None, note=None):
    with open(ops_path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "phase": phase, "argv": argv, "cwd": str(cwd),
                            "envTemp": os.environ.get("TEMP"), "exit": exit_code,
                            "logs": logs or [], "note": note}, ensure_ascii=False) + "\n")

runtime_check = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/schema-nine-fix/runtime-check.mjs")
assert runtime_check.is_file(), runtime_check
scripts_dir = DELIVERY / "scripts"
scripts_dir.mkdir(parents=True, exist_ok=True)
shutil.copyfile(ROOT / "reused/scripts/cli-hook.mjs", scripts_dir / "cli-hook.mjs")
env_meta = {
    "engine": str(ROOT / "root/runtime/pi-apk"),
    "root": str(ROOT / "root"),
    "sourceRuntimeCheck": str(runtime_check),
}
(scripts_dir / "schema-cli-env.json").write_text(json.dumps(env_meta, indent=2), encoding="utf-8")
(ROOT / "checks/schema-cli-env.json").write_text(json.dumps(env_meta, indent=2), encoding="utf-8")

argv = [r"F:/Program Files/Python314/python.exe", str(scripts_dir / "run_schema_cli.py")]
r = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=600)
(ROOT / "checks/logs/schema-cli-11.stdout.txt").write_text(r.stdout, encoding="utf-8")
(ROOT / "checks/logs/schema-cli-11.stderr.txt").write_text(r.stderr, encoding="utf-8")
shutil.copyfile(ROOT / "checks/logs/schema-cli-11.stdout.txt", DELIVERY / "checks/logs/schema-cli-11.stdout.txt")
shutil.copyfile(ROOT / "checks/logs/schema-cli-11.stderr.txt", DELIVERY / "checks/logs/schema-cli-11.stderr.txt")
result = DELIVERY / "checks/SCHEMA-MAIN-CLI-rebuilt.json"
record = {"argv": argv, "cwd": str(ROOT), "exit": r.returncode,
          "envMeta": env_meta, "runtimeCheckSha256": sh(runtime_check),
          "engineCliSha256": sh(ROOT / "root/runtime/pi-apk/dist/bundle/cli.js"),
          "result": "checks/SCHEMA-MAIN-CLI-rebuilt.json" if result.is_file() else None,
          "resultSha256": sh(result), "stdout": "checks/logs/schema-cli-11.stdout.txt", "stdoutSha256": sh(ROOT / "checks/logs/schema-cli-11.stdout.txt"),
          "stderr": "checks/logs/schema-cli-11.stderr.txt", "stderrSha256": sh(ROOT / "checks/logs/schema-cli-11.stderr.txt")}
(ROOT / "checks/SCHEMA-MAIN-CLI-run.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
shutil.copyfile(ROOT / "checks/SCHEMA-MAIN-CLI-run.json", DELIVERY / "checks/SCHEMA-MAIN-CLI-run.json")
assert r.returncode == 0, (r.returncode, r.stdout[-2000:], r.stderr[-3000:])
assert result.is_file()
log_op("schema-cli-11-cases", argv, str(ROOT), r.returncode,
       [{"path": "checks/SCHEMA-MAIN-CLI-rebuilt.json", "sha256": sh(result)},
        {"path": "checks/logs/schema-cli-11.stdout.txt", "sha256": sh(ROOT / "checks/logs/schema-cli-11.stdout.txt")}],
       "11 fixed schema CLI cases on rebuilt patched dist/bundle/cli.js with unchanged expectations; local faux; network-denying hook; results in checks/SCHEMA-MAIN-CLI-rebuilt.json.")
print(r.stdout.strip()[-2000:])
print("STDERR:", r.stderr.strip()[:1000])
