#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""P10: clean DS4's own TEMP root after every deliverable is archived and
double-read. Safety: resolve the absolute path, assert it is exactly the
recorded root under the system TEMP, assert no live process references it,
delete natively, then re-read absence. Any policy refusal is recorded, not
worked around."""
import json, os, shutil, subprocess, sys, time

T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
OUT = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4\checks"
os.makedirs(OUT, exist_ok=True)
rec = {"classification": "FACT", "root": T, "startedUtc": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
       "steps": [], "deleted": False}

def step(name, **kw):
    rec["steps"].append({"step": name, **kw})
    print(json.dumps({"step": name, **{k: v for k, v in kw.items() if k in ("ok", "exit", "detail")}}, ensure_ascii=False), flush=True)

# safety 1: exact path and inside system TEMP
resolved = os.path.realpath(T)
temp_root = os.path.realpath(os.environ.get("TEMP") or r"C:\Users\12648\AppData\Local\Temp")
ok_path = resolved == T and resolved != temp_root and resolved.startswith(temp_root + os.sep) \
          and os.path.basename(resolved) == "pi-ds4-20261105-150923"
step("path-safety", ok=ok_path, detail=resolved)
if not ok_path:
    rec["refused"] = "path safety failed"
    json.dump(rec, open(os.path.join(OUT, "P10-cleanup.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sys.exit(2)

# safety 2: no live process command line references this root (our own runner's shell excluded)
ps = subprocess.run(["powershell", "-NoProfile", "-Command",
                     "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*pi-ds4-20261105-150923*' } | "
                     "Select-Object ProcessId,Name,CommandLine | ConvertTo-Json -Compress"],
                    capture_output=True, text=True, timeout=120)
procs = []
try:
    v = json.loads(ps.stdout) if ps.stdout.strip() else []
    procs = v if isinstance(v, list) else [v]
except Exception:
    procs = []
procs = [p for p in procs if p.get("ProcessId") != os.getpid()
         and "Get-CimInstance" not in (p.get("CommandLine") or "")
         and "P10_cleanup" not in (p.get("CommandLine") or "")]
step("no-live-process", ok=len(procs) == 0, detail=json.dumps(procs)[:1500])
if procs:
    rec["refused"] = "live process references root"
    json.dump(rec, open(os.path.join(OUT, "P10-cleanup.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sys.exit(2)

# archive a small manifest of what gets deleted
manifest = []
for dirpath, _, names in os.walk(T):
    for n in names:
        p = os.path.join(dirpath, n)
        try:
            manifest.append({"path": os.path.relpath(p, T).replace("\\", "/"), "bytes": os.path.getsize(p)})
        except OSError:
            pass
json.dump(manifest, open(os.path.join(OUT, "P10-deleted-manifest.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=2)
step("manifest", ok=True, detail=f"{len(manifest)} files")

# delete natively; first refusal recorded, then clear Windows read-only bits (git pack files) and retry once
import stat as _stat
def clear_readonly(root):
    cleared = 0
    for dp, _, names in os.walk(root):
        for n in names:
            p = os.path.join(dp, n)
            try:
                mode = os.stat(p).st_mode
                if not (mode & _stat.S_IWRITE):
                    os.chmod(p, mode | _stat.S_IWRITE)
                    cleared += 1
            except OSError:
                pass
    return cleared

def onerror(func, path, exc_info):
    try:
        os.chmod(path, _stat.S_IWRITE)
        func(path)
    except Exception:
        raise

try:
    shutil.rmtree(T, onerror=onerror)
    step("delete", ok=True)
except Exception as e:
    step("delete-first-attempt", ok=False, detail=f"{type(e).__name__}: {e}")
    rec["firstDeleteError"] = f"{type(e).__name__}: {e}"
    cleared = clear_readonly(T) if os.path.exists(T) else 0
    step("clear-readonly", ok=True, detail=f"{cleared} files")
    try:
        shutil.rmtree(T, onerror=onerror)
        step("delete-retry", ok=True)
    except Exception as e2:
        step("delete-retry", ok=False, detail=f"{type(e2).__name__}: {e2}")
        rec["error"] = f"{type(e2).__name__}: {e2}"
        json.dump(rec, open(os.path.join(OUT, "P10-cleanup.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        sys.exit(1)

# re-read absence
absent = not os.path.exists(T) and not os.path.exists(resolved)
step("reread-absent", ok=absent)
rec["deleted"] = absent
rec["finishedUtc"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
rec["pass"] = absent
json.dump(rec, open(os.path.join(OUT, "P10-cleanup.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({"pass": rec["pass"]}))
sys.exit(0 if rec["pass"] else 1)
