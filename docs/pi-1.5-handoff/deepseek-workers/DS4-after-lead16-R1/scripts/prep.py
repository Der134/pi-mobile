from pathlib import Path
import hashlib, io, json, os, secrets, stat, subprocess, tarfile, zipfile

DELIVERY = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1")
PROJECT = Path(r"F:/workspace/pi-mobile")
sha = lambda b: hashlib.sha256(b).hexdigest()
assert not (DELIVERY / "TEMP.json").exists(), "TEMP.json already exists - refusing to overwrite"

ws_root = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"])
assert str(ws_root).upper().startswith("D:\\PIANDROIDTEMP\\WORKSPACES"), ws_root
work = ws_root / ("pipocket-ds4-r1-20261106-" + secrets.token_hex(4))
work.mkdir(parents=True)
assert str(Path(os.environ["TEMP"])).upper() == "D:\\PIANDROIDTEMP\\TEMP", os.environ["TEMP"]
(DELIVERY / "TEMP.json").write_text(json.dumps({
    "root": str(work),
    "owner": "DS4-after-lead16-R1 worker (root session) 2026-11-06",
    "createdBy": "scripts/prep.py",
    "tempEnv": {"TEMP": os.environ["TEMP"], "TMPDIR": os.environ.get("TMPDIR")},
    "workspaceRoot": str(ws_root),
    "oldDeniedRootsTouched": False,
}, indent=2), encoding="utf-8")

log = {"tempRoot": str(work), "steps": []}
def step(label, **kw):
    log["steps"].append({"step": label, **kw})
    print(json.dumps({"step": label, **kw}, ensure_ascii=False), flush=True)

status = {}
for label, path in [("root", PROJECT), ("app", PROJECT / "pipocket")]:
    head = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True)
    st = subprocess.run(["git", "-C", str(path), "status", "--porcelain=v1"], capture_output=True, text=True)
    assert head.returncode == 0 and st.returncode == 0
    (DELIVERY / (label + "-status-before.txt")).write_bytes(st.stdout.encode("utf-8"))
    status[label] = {"head": head.stdout.strip(), "porcelainLines": len([l for l in st.stdout.splitlines() if l.strip()])}
step("repo-state", **status)

source = PROJECT / "docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip"
data = source.read_bytes()
assert len(data) == 427334154, len(data)
assert sha(data) == "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659", sha(data)
del data
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    infos = z.infolist()
    assert len(infos) == 622, len(infos)
    for m in infos:
        p = Path(m.filename)
        assert not p.is_absolute(), m.filename
        assert ".." not in p.parts, m.filename
        assert not stat.S_ISLNK(m.external_attr >> 16), m.filename
    z.extractall(work / "src")
step("baseline-zip", bytes=427334154, sha256=sha(source.read_bytes()), members=622, safe=True)

engine = work / "src/app/assets/engine"
assets = {}
for name, expected in [
    ("pi.tgz", "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505"),
    ("npm.tgz", "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866"),
]:
    raw = (engine / name).read_bytes()
    assert sha(raw) == expected, (name, sha(raw))
    target = work / "root/runtime"
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            assert (target / m.name).resolve().is_relative_to(target.resolve()), m.name
            assert m.isfile() or m.isdir() or m.issym() or m.islnk(), m.name
        tar.extractall(target, filter="data")
    assets[name] = {"sha256": expected, "bytes": len(raw)}
manifest_raw = (engine / "engine_manifest.json").read_bytes()
assert sha(manifest_raw) == "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2"
step("engine-assets", assets=assets, engineManifest=json.loads(manifest_raw))

runtime = work / "root/runtime"
pkg_path = runtime / "pi-apk/package.json"
pkg = json.loads(pkg_path.read_text(encoding="utf-8")) if pkg_path.exists() else None
if pkg is None:
    step("runtime-layout", entries=sorted(p.name for p in runtime.iterdir()))
else:
    step("pi-apk-package", pkgName=pkg.get("name"), version=pkg.get("version"), bin=pkg.get("bin"))

for d in ["agent", "home", "cwd", "logs", "tmp"]:
    (work / "root" / d).mkdir(exist_ok=True)
(work / "tools/scenarios").mkdir(parents=True)

official = PROJECT / "docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz"
raw = official.read_bytes()
assert sha(raw) == "1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3", sha(raw)
step("official-source", bytes=len(raw), sha256=sha(raw))

(DELIVERY / "checks").mkdir(exist_ok=True)
(DELIVERY / "checks/prep.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
print("TEMP=" + str(work))
