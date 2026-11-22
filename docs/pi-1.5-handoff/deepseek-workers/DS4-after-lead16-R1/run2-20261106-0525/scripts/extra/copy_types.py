
from pathlib import Path
import hashlib, json, os, shutil, subprocess
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
sha = lambda b: hashlib.sha256(b).hexdigest()
def sh(p):
    p = Path(p)
    return sha(p.read_bytes()) if p.is_file() else None
dst = ROOT / "node_modules"
src = Path(r"F:\Pi\node_modules")
assert src.is_dir()
if dst.exists() or dst.is_symlink():
    if dst.is_symlink():
        dst.unlink()
    else:
        shutil.rmtree(dst)
r = subprocess.run(["cmd", "/c", "mklink", "/J", str(dst), str(src)], capture_output=True, text=True, encoding="utf-8")
assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
candidates = ["openai", "partial-json", "typebox", "undici-types", "@types/node", "json-schema-to-ts", "ws"]
versions, hashes = {}, {}
for name in candidates:
    pkg = src / name / "package.json"
    if pkg.is_file():
        versions[name] = json.loads(pkg.read_text(encoding="utf-8")).get("version")
        hashes[name] = sh(pkg)
    else:
        versions[name] = None
rec = {"classification": "FACT",
       "purpose": "Offline TypeScript dependency environment for the strict tsc harness only (tsconfig types:[node] and bare imports such as openai/partial-json/typebox). Not shipped, not product, not part of App assets. Same environment for baseline and patched runs.",
       "kind": "directory junction", "path": str(dst), "target": str(src),
       "targetMode": "read-only use; source tree not modified",
       "packageVersions": versions, "packageJsonSha256": hashes,
       "typescript": {"entry": "D:/Programs/cursor/resources/app/extensions/node_modules/typescript/lib/_tsc.js",
                      "version": json.loads(Path("D:/Programs/cursor/resources/app/extensions/node_modules/typescript/package.json").read_text(encoding="utf-8"))["version"]},
       "network": "not used"}
(DELIVERY / "checks/TYPE-ENV.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(rec, indent=2))
