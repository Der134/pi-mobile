
from pathlib import Path
import hashlib, json, os, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-R2-20261106-1105")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R2")
sha = lambda b: hashlib.sha256(b).hexdigest()
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")
assert ROOT.is_dir()
junction = ROOT / "node_modules"
target = Path(r"F:\Pi\node_modules")
probe = target / "@types/node/index.d.ts"
assert probe.is_file()
if junction.exists() or junction.is_symlink():
    r = subprocess.run(["cmd", "/c", "rmdir", str(junction)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, (r.stdout, r.stderr)
assert not junction.exists()
assert probe.is_file()
files = [p for p in ROOT.rglob("*") if p.is_file()]
count = len(files)
total = sum(p.stat().st_size for p in files)
r = subprocess.run(["cmd", "/c", "rmdir", "/s", "/q", str(ROOT)], capture_output=True, text=True, encoding="utf-8")
still = ROOT.exists()
rec = {"classification": "FACT", "at": now(), "tempRoot": str(ROOT),
       "owner": "DS4-after-lead16-R2 worker (R1 receipt follow-up)",
       "preDelete": {"files": count, "bytes": total},
       "method": "junction removed first via native cmd rmdir (no traversal into F:/Pi), then native cmd rmdir /s /q on the resolved absolute unique task root under D:/PiAndroidTemp/workspaces",
       "argv": ["cmd", "/c", "rmdir", "/s", "/q", str(ROOT)], "exitCode": r.returncode,
       "stdout": r.stdout, "stderr": r.stderr, "deleted": not still, "stillExistsAfter": still,
       "junctionTargetIntact": {"target": str(target), "probe": str(probe), "exists": probe.is_file()},
       "automatedApprovalDenied": False, "oldDeniedRootsTouched": False,
       "note": "All delivery artifacts were written and sealed with double-read SHA256 after this cleanup; the delivery does not depend on the cleaned TEMP."}
(DELIVERY / "CLEANUP.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
with open(DELIVERY / "OPERATIONS.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"at": now(), "phase": "cleanup-task-temp", "argv": rec["argv"], "cwd": str(DELIVERY),
                        "exit": r.returncode, "logs": [{"path": "CLEANUP.json", "sha256": sha((DELIVERY / "CLEANUP.json").read_bytes())}],
                        "note": f"Junction removed safely then task TEMP deleted; preDelete files={count} bytes={total}; stillExistsAfter={still}; F:/Pi junction target intact={probe.is_file()}."}, ensure_ascii=False) + "\n")
print(json.dumps({"cleanup": "done" if not still else "FAILED", "files": count, "bytes": total, "exit": r.returncode, "junctionTargetIntact": probe.is_file()}, indent=2))
