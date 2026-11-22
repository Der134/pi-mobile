
from pathlib import Path
import difflib, hashlib, json, os, shutil, time

ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
PROJECT = Path(r"F:\workspace\pi-mobile")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")

pairs = [
    ("deepseek-workers\\\\DS4-after-lead16-R1", "deepseek-workers\\\\DS4-after-lead16-R1\\\\run2-20261106-0525"),
    ("deepseek-workers/DS4-after-lead16-R1", "deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525"),
    ("pipocket-ds4-r1-20261106-b6ea8742", "DS4-after-lead16-R1-20261106-0510"),
]
names = ["probe_green.py", "probe_modules.mjs", "run_schema_cli.py", "P2_six_package_load.py",
         "P4_run_matrix.py", "P8_run_ask_todo_dialogs.py", "assemble.py"]
records = {"classification": "FACT", "generatedAt": now(),
           "policy": "Prior-delivery scripts reused as-is except path/env adaptation; assertions unchanged; exact diffs archived.",
           "replacements": [{"from": a, "to": b} for a, b in pairs] + [{"from": "provider_request_probe.py", "to": "probe_modules.mjs providerRequest stub", "reason": "note in prior probe_green.py pointed to a script not present in prior delivery; module-level provider request stub carries that evidence"}],
           "files": {}}
(ROOT / "logs").mkdir(exist_ok=True)
D = DELIVERY / "scripts"
D.mkdir(parents=True, exist_ok=True)
for name in names:
    src = ROOT / "reused/scripts" / name
    text = src.read_text(encoding="utf-8")
    new = text
    for a, b in pairs:
        new = new.replace(a, b)
    new = new.replace("provider_request_probe.py", "probe_modules.mjs providerRequest stub")
    out = ROOT / "scripts" / name
    out.write_text(new, encoding="utf-8", newline="\n")
    shutil.copyfile(out, D / name)
    diff = "".join(difflib.unified_diff(text.splitlines(keepends=True), new.splitlines(keepends=True),
                                        fromfile="reused/" + name, tofile="scripts/" + name, n=3))
    diff_path = ROOT / "logs" / ("adapter-" + name + ".diff")
    diff_path.write_text(diff, encoding="utf-8", newline="\n")
    records["files"][name] = {"reusedSha256": sh(src), "adaptedSha256": sh(out),
                              "changed": text != new, "diff": "logs/" + diff_path.name,
                              "diffSha256": sh(diff_path)}
(DELIVERY / "checks").mkdir(parents=True, exist_ok=True)
(DELIVERY / "checks/REUSE-ADAPTATIONS.json").write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")

# regression fixtures used by the reused P2/P4/P8 scripts are resolved from TEMP tools dirs
scen = ROOT / "reused/scenario-fixtures"
for d in ["tools", "tools/scenarios"]:
    (ROOT / d).mkdir(parents=True, exist_ok=True)
    for p in scen.rglob("*"):
        if p.is_file():
            dst = ROOT / d / p.relative_to(scen)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dst)
print(json.dumps({"adapted": records["files"], "fixturesCopiedTo": ["tools", "tools/scenarios"]}, indent=1))
