#!/usr/bin/env python3
"""Create one isolated experiment root under this worker's own TEMP.

Layout (everything new; nothing pre-existing is touched):
  <exp>/repo                       junction -> <TEMP>/repo            (original test bytes)
  <exp>/fixtures/cases.json        case entries rewritten to <exp>/fixtures/cases/...
  <exp>/fixtures/holder.mjs        copy
  <exp>/fixtures/native/libnode.so copy of node.exe (declared fake nativeLibraryDir)
  <exp>/fixtures/pristine/{pi-apk,npm}   junctions to the prepared pristine trees
  <exp>/fixtures/pristine/marker-valid.json copy
  <exp>/fixtures/cases/<fresh cases>     NEW dirs, only pihome/settings.json (never installed)
argv: <tempRoot> <expName> [caseName ...]   (default: fresh + fresh-bad-manifest)
"""
import json, os, shutil, subprocess, sys

TEMP_ROOT = os.path.normpath(sys.argv[1])
EXP = os.path.normpath(os.path.join(TEMP_ROOT, sys.argv[2]))
CASES = sys.argv[3:] or ["fresh", "fresh-bad-manifest"]
SRC_FIX = os.path.join(TEMP_ROOT, "fixtures")
SRC_CFG = json.load(open(os.path.join(SRC_FIX, "cases.json"), encoding="utf-8"))
NODE = r"D:\Programs\nodejs\node.exe"

assert not os.path.exists(EXP), EXP + " must not exist"
os.makedirs(os.path.join(EXP, "fixtures", "cases"))
subprocess.run(["cmd", "/c", "mklink", "/J", os.path.join(EXP, "repo"), os.path.join(TEMP_ROOT, "repo")],
               check=True, capture_output=True)
shutil.copyfile(os.path.join(SRC_FIX, "holder.mjs"), os.path.join(EXP, "fixtures", "holder.mjs"))
os.makedirs(os.path.join(EXP, "fixtures", "native"))
shutil.copyfile(NODE, os.path.join(EXP, "fixtures", "native", "libnode.so"))
os.makedirs(os.path.join(EXP, "fixtures", "pristine"))
for name in ["pi-apk", "npm"]:
    subprocess.run(["cmd", "/c", "mklink", "/J", os.path.join(EXP, "fixtures", "pristine", name),
                    os.path.join(SRC_FIX, "pristine", name)], check=True, capture_output=True)
shutil.copyfile(os.path.join(SRC_FIX, "pristine", "marker-valid.json"),
                os.path.join(EXP, "fixtures", "pristine", "marker-valid.json"))

def rewrite(entry):
    e = dict(entry)
    for key in ["dir", "support", "settings"]:
        p = entry[key]
        rel = os.path.relpath(p, SRC_FIX).replace("\\", "/")
        e[key] = os.path.normpath(os.path.join(EXP, "fixtures", rel))
    return e

kept, out_cases = [], []
for c in SRC_CFG["cases"]:
    if c["name"] in CASES:
        e = rewrite(c)
        os.makedirs(os.path.dirname(e["settings"]), exist_ok=True)
        with open(e["settings"], "w", encoding="utf-8") as f:
            f.write('{"sentinel":42}')
        kept.append(c["name"])
        out_cases.append(e)
assert set(kept) == set(CASES), (kept, CASES)
cfg = dict(SRC_CFG)
cfg["root"] = os.path.join(EXP, "fixtures")
cfg["cases"] = out_cases
with open(os.path.join(EXP, "fixtures", "cases.json"), "w", encoding="utf-8") as f:
    f.write(json.dumps(cfg, indent=2, ensure_ascii=False))
print(json.dumps({"exp": EXP, "cases": kept,
                  "supports": [c["support"] for c in out_cases]}, ensure_ascii=False))
