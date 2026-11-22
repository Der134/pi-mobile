
from pathlib import Path
import hashlib, json, os, shutil, subprocess, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
sha = lambda b: hashlib.sha256(b).hexdigest()
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")

assert ROOT.is_dir(), ROOT
junction = ROOT / "node_modules"
junction_target = Path(r"F:\Pi\node_modules")
target_probe = junction_target / "@types/node/index.d.ts"
assert target_probe.is_file()
# remove junction first so a recursive delete can never traverse into the external target
if junction.exists() or junction.is_symlink():
    r = subprocess.run(["cmd", "/c", "rmdir", str(junction)], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
assert not junction.exists()
assert target_probe.is_file() and target_probe.parent.is_dir(), "junction target must remain intact"
files = [p for p in ROOT.rglob("*") if p.is_file()]
total_bytes = sum(p.stat().st_size for p in files)
count = len(files)
r = subprocess.run([  # native delete of the known unique task root
    "cmd", "/c", "rmdir", "/s", "/q", str(ROOT)
], capture_output=True, text=True, encoding="utf-8")
still = ROOT.exists()
rec = {"classification": "FACT", "at": now(), "tempRoot": str(ROOT),
       "owner": "DS4-after-lead16-R1 run2 worker (independent re-run)",
       "preDelete": {"files": count, "bytes": total_bytes},
       "method": "removed the node_modules directory junction first via native cmd rmdir (no traversal into F:/Pi), then native cmd rmdir /s /q on the resolved absolute unique task root under D:/PiAndroidTemp/workspaces",
       "argv": ["cmd", "/c", "rmdir", "/s", "/q", str(ROOT)],
       "exitCode": r.returncode, "stdout": r.stdout, "stderr": r.stderr,
       "deleted": not still, "stillExistsAfter": still,
       "junctionTargetIntact": {"target": str(junction_target), "probe": str(target_probe), "exists": target_probe.is_file()},
       "automatedApprovalDenied": False, "oldDeniedRootsTouched": False,
       "note": "All delivery artifacts had been written and (after this cleanup) sealed with double-read SHA256; this delivery does not depend on the cleaned TEMP."}
(DELIVERY / "CLEANUP.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
with open(DELIVERY / "OPERATIONS.jsonl", "a", encoding="utf-8") as f:
    f.write(json.dumps({"at": now(), "phase": "cleanup-task-temp", "argv": rec["argv"], "cwd": str(DELIVERY),
                        "exit": r.returncode, "logs": [{"path": "CLEANUP.json", "sha256": sha((DELIVERY / "CLEANUP.json").read_bytes())}],
                        "note": f"Junction removed safely then task TEMP deleted; preDelete files={count} bytes={total_bytes}; stillExistsAfter={still}; F:/Pi junction target intact={target_probe.is_file()}."}, ensure_ascii=False) + "\n")
print(json.dumps({"cleanup": "done" if not still else "FAILED", "files": count, "bytes": total_bytes,
                  "exit": r.returncode, "junctionTargetIntact": target_probe.is_file()}, indent=2))
