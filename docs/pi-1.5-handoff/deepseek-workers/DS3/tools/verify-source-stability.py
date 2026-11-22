import hashlib, json
from pathlib import Path
PROJ = Path(r"F:/workspace/pi-mobile")
WORK = Path(r"C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-ds3-20261105-150917")
DELIV = PROJ / "docs/pi-1.5-handoff/deepseek-workers/DS3"
manifest = json.loads((PROJ / "docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json").read_text(encoding="utf-8"))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
src = WORK / "src"
mismatch, missing = [], []
for m in manifest:
    p = src / m["path"]
    if not p.is_file():
        missing.append(m["path"]); continue
    if sha(p) != m["sha256"] or p.stat().st_size != m["bytes"]:
        mismatch.append(m["path"])
live = {str(p.relative_to(src)).replace("\\", "/") for p in src.rglob("*") if p.is_file() and ".git" not in p.parts}
expected = {m["path"] for m in manifest}
extra = sorted(live - expected)
product_unchanged = not missing and not mismatch and extra == ["app/test/runtime/ds3_frame_latency_test.dart"]
out = {"manifestEntries": len(manifest), "missing": missing, "mismatch": mismatch,
       "extraFiles": extra, "productBytesUnchanged": not missing and not mismatch,
       "extraIsOnlyDs3Test": extra == ["app/test/runtime/ds3_frame_latency_test.dart"],
       "git": "working copy .git is a local empty init used only for diff/patch bookkeeping; it is not part of the delivered source"}
(DELIV / "checks" / "SOURCE-STABILITY.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
