# COPIED VERBATIM from F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16/prep-fixtures.py
# (sha256 of that source file is recorded in checks/FIXTURE-SCRIPT-COPY.json).
# This round only changed argv values (D: task root instead of the old C: TEMP); no logic change.
#!/usr/bin/env python3
"""DS1-after-lead16 fixture prep.

Derived from the archived DS1-R2 checks/fixtures/prep_cases.py (read-only source) and the
leader FINAL16 adaptation (FINAL16/fixtures.py): same case set, same marker semantics, but
the pristine trees come from the FROZEN candidate-source assets (asset16 pi.tgz / npm.tgz)
and every root is inside this worker's own fresh TEMP. Nothing pre-existing is deleted:
each target directory is asserted absent before creation.
"""
from pathlib import Path
import hashlib, json, io, shutil, sys, tarfile

REPO = Path(sys.argv[1])            # <TEMP>/repo
FIXTURES = Path(sys.argv[2])        # <TEMP>/fixtures  (DS1R2_ROOT == DS1_CLOSEOUT_ROOT/fixtures)
NODE = Path(sys.argv[3])
OUT_JSON = Path(sys.argv[4])

APP = REPO / "app"
PI_TGZ = APP / "assets/engine/pi.tgz"
NPM_TGZ = APP / "assets/engine/npm.tgz"
PI_SHA_EXPECT = "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505"
NPM_SHA_EXPECT = "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def fnv(b):
    # identical to Dart EngineAssetTransaction._hash: 64-bit wrap, negative hex when high bit set
    v = 0xcbf29ce484222325
    for x in b:
        v = ((v ^ x) * 0x100000001b3) & 0xffffffffffffffff
    if v >= 1 << 63:
        v -= 1 << 64
    return ('-' + format(-v, 'x')) if v < 0 else format(v, 'x')

assert sha(PI_TGZ) == PI_SHA_EXPECT, sha(PI_TGZ)
assert sha(NPM_TGZ) == NPM_SHA_EXPECT, sha(NPM_TGZ)
assert NODE.exists(), str(NODE)
assert not FIXTURES.exists(), "fixture root must not exist yet"
FIXTURES.mkdir(parents=True)

pristine = FIXTURES / "pristine"
assert not pristine.exists()
pristine.mkdir()
with tarfile.open(PI_TGZ) as t:
    t.extractall(pristine, filter="data")
pi = pristine / "pi-apk"
piVersion = json.loads((pi / "package.json").read_text(encoding="utf8"))["version"]

npm = pristine / "npm"
assert not npm.exists()
npm.mkdir()
with tarfile.open(NPM_TGZ) as t:
    for rel in ["package.json", "bin/npm-cli.js", "lib/cli.js"]:
        m = next(m for m in t.getmembers() if m.isfile() and m.name.split("/", 1)[-1] == rel)
        f = npm / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(t.extractfile(m).read())
npmVersion = json.loads((npm / "package.json").read_text(encoding="utf8"))["version"]

marker = {
    "assetVersion": 13, "piVersion": piVersion, "npmVersion": npmVersion,
    "piArchiveHash": "frozen-asset16-pi-tgz-fixture-archive-hash",
    "npmArchiveHash": "frozen-asset16-npm-tgz-fixture-archive-hash",
    "piCliHash": fnv((pi / "dist/bundle/cli.js").read_bytes()),
    "npmCliHash": fnv((npm / "bin/npm-cli.js").read_bytes()),
}
(pristine / "marker-valid.json").write_text(json.dumps(marker), encoding="utf8")

# assetVersion 14 is what the frozen APK manifest declares; fixture marker is 13 so the
# "version-mismatch" held case keeps the leader's original judgement (old 13 vs new 14).
valid14 = json.dumps({"assetVersion": 14, "piVersion": piVersion})
valid13 = json.dumps({"assetVersion": 13, "piVersion": piVersion})
broken = "{not-json"

native = FIXTURES / "native"
assert not native.exists()
native.mkdir()
shutil.copyfile(NODE, native / "libnode.so")

holder = (
    "import fs from 'node:fs';\n"
    "import path from 'node:path';\n"
    "import {pathToFileURL} from 'node:url';\n"
    "const [modulePath,target,flag,holdMs]=process.argv.slice(2);\n"
    "const {FileSettingsStorage}=await import(pathToFileURL(modulePath).href);\n"
    "new FileSettingsStorage(path.dirname(target),path.dirname(target)).withLock('global',(text)=>{\n"
    " const settings=JSON.parse(text); settings.realPiWriter=1;\n"
    " fs.writeFileSync(flag,'held');\n"
    " Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,Number(holdMs));\n"
    " return JSON.stringify(settings);\n"
    "});\n"
)
(FIXTURES / "holder.mjs").write_text(holder, encoding="utf8")

cases_dir = FIXTURES / "cases"
assert not cases_dir.exists()
cases_dir.mkdir()
cases = []

def mk(name, kind, manifest, repair_manifest=None, repair=None):
    cdir = cases_dir / name
    assert not cdir.exists()
    support = cdir / "support"
    shutil.copytree(pi, support / "pi-apk")
    shutil.copytree(npm, support / "npm")
    if kind == "held" and repair != "marker-missing":
        (support / ".engine-assets-active.json").write_text(json.dumps(marker), encoding="utf8")
    settings = support / "pihome" / "settings.json"
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text('{"sentinel":42}', encoding="utf8")
    if repair == "jiti":
        src = support / "pi-apk/node_modules/jiti/package.json"
        (cdir / "jiti-restore.json").write_bytes(src.read_bytes())
        src.unlink()
    entry = {"name": name, "kind": kind, "dir": str(cdir), "support": str(support),
             "settings": str(settings), "manifest": manifest,
             "repairManifest": repair_manifest, "repair": repair}
    if kind == "held":
        entry["oldInstalled"] = repair != "marker-missing"
    cases.append(entry)

def mk_fresh(name, manifest):
    cdir = cases_dir / name
    assert not cdir.exists()
    support = cdir / "support"
    settings = support / "pihome" / "settings.json"
    settings.parent.mkdir(parents=True, exist_ok=True)
    settings.write_text('{"sentinel":42}', encoding="utf8")
    cases.append({"name": name, "kind": "fresh", "dir": str(cdir), "support": str(support),
                  "settings": str(settings), "manifest": manifest,
                  "repairManifest": None, "repair": None})

mk("version-mismatch", "held", valid14, valid13, None)
mk("bad-manifest", "held", broken, valid13, None)
mk("missing-marker", "held", valid14, valid13, "marker-missing")
mk("incomplete-bundle", "held", valid14, valid13, "jiti")
mk_fresh("fresh", valid14)
mk_fresh("fresh-bad-manifest", broken)

node_str = str(NODE).replace("\\", "/")
config = {"root": str(FIXTURES), "node": node_str, "piVersion": piVersion, "npmVersion": npmVersion,
          "marker": marker, "cases": cases,
          "scope": "self-created fixture trees inside this worker's own TEMP from frozen candidate assets; no user data, no credentials"}
(FIXTURES / "cases.json").write_text(json.dumps(config, indent=2), encoding="utf8")

summary = {"fixtures": str(FIXTURES), "piVersion": piVersion, "npmVersion": npmVersion,
           "caseCount": len(cases), "cases": [c["name"] for c in cases],
           "pristinePiFiles": sum(1 for _ in pi.rglob("*") if _.is_file()),
           "pristinePiBytes": sum(_.stat().st_size for _ in pi.rglob("*") if _.is_file()),
           "marker": marker, "piTgz": str(PI_TGZ), "piTgzSha256": sha(PI_TGZ),
           "npmTgz": str(NPM_TGZ), "npmTgzSha256": sha(NPM_TGZ),
           "nodeExe": str(NODE)}
OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
OUT_JSON.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf8")
print(json.dumps(summary, ensure_ascii=False))