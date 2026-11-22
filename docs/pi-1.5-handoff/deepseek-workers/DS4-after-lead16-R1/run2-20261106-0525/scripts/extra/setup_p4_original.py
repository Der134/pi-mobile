
from pathlib import Path
import hashlib, json, shutil
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
pkg_src = ROOT / "root/runtime/npm/pipocket-extensions/node_modules/pi-powerline-footer"
assert pkg_src.is_dir(), pkg_src
orig_index_src = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C4-R1/main-task/powerline-index.before.ts")
assert orig_index_src.is_file()
assert sh(orig_index_src) == "17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd", sh(orig_index_src)
rb = ROOT / "tools/powerline-original"
if rb.exists():
    shutil.rmtree(rb)
shutil.copytree(pkg_src, rb)
final_index_sha = sh(pkg_src / "index.ts")
shutil.copyfile(orig_index_src, rb / "index.ts")
assert sh(rb / "index.ts") == "17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd"
rec = {"classification": "FACT",
       "purpose": "Controlled red fixture for powerline matrix: same 0.22.0 package tree as the bundled runtime, only index.ts replaced by the original 0.22.0 file; proves green frames come from patched extension.",
       "packageRoot": str(rb), "copiedFrom": str(pkg_src),
       "packageFiles": len([p for p in rb.rglob("*") if p.is_file()]),
       "originalIndex": {"source": str(orig_index_src), "sha256": sh(rb / "index.ts"), "bytes": (rb / "index.ts").stat().st_size},
       "bundledFinalIndex": {"path": str(pkg_src / "index.ts"), "sha256": final_index_sha, "bytes": (pkg_src / "index.ts").stat().st_size},
       "packageJsonVersion": json.loads((rb / "package.json").read_text(encoding="utf-8")).get("version")}
(DELIVERY / "checks/P4-RED-FIXTURE.json").write_text(json.dumps(rec, indent=2), encoding="utf-8")
print(json.dumps(rec, indent=2))
