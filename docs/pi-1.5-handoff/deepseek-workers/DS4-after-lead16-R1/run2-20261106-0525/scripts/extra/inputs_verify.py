
import hashlib, json, os, subprocess, sys, time, zipfile

root = r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510"
zip_path = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\candidate-source.zip"
checks_dir = os.path.join(root, "checks")
os.makedirs(checks_dir, exist_ok=True)

def sha256_file(p, chunk=4 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

out = {
    "argv": sys.argv,
    "cwd": os.getcwd(),
    "startedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    "env": {k: os.environ.get(k) for k in ("TEMP", "TMP", "TMPDIR", "PI_ANDROID_WORKSPACE_ROOT")},
    "python": sys.version,
}

t0 = time.time()
out["candidate"] = {"path": zip_path, "size": os.path.getsize(zip_path), "sha256": sha256_file(zip_path)}
out["candidate"]["hashSeconds"] = round(time.time() - t0, 3)

t1 = time.time()
with zipfile.ZipFile(zip_path) as z:
    out["zip"] = {
        "memberCount": len(z.infolist()),
        "fileMemberCount": sum(1 for i in z.infolist() if not i.is_dir()),
        "dirMemberCount": sum(1 for i in z.infolist() if i.is_dir()),
        "testzipBadMember": z.testzip(),
        "namesSample": [i.filename for i in z.infolist()[:15]],
    }
    unsafe = []
    for i in z.infolist():
        name = i.filename
        parts = name.replace("\\", "/").split("/")
        if name.startswith("/") or parts[0].endswith(":") or any(p == ".." for p in parts):
            unsafe.append(name)
        mode = (i.external_attr >> 16) & 0o170000
        if mode == 0o120000:
            unsafe.append("SYMLINK:" + name)
    out["zip"]["unsafeMembers"] = unsafe
    out["zip"]["unsafeCount"] = len(unsafe)
    internal = {}
    for i in z.infolist():
        base = i.filename.replace("\\", "/").rsplit("/", 1)[-1]
        if base in ("pi.tgz", "npm.tgz", "engine_manifest.json"):
            h = hashlib.sha256()
            n = 0
            with z.open(i) as f:
                while True:
                    b = f.read(4 << 20)
                    if not b:
                        break
                    h.update(b)
                    n += len(b)
            internal.setdefault(base, []).append({"member": i.filename, "size": n, "sha256": h.hexdigest()})
    out["zip"]["internal"] = internal
    ems = [x for v in internal.values() for x in v if x["member"].endswith("engine_manifest.json")]
    if ems:
        name = ems[0]["member"]
        out["zip"]["engineManifestContent"] = z.read(name).decode("utf-8", "replace")[:500]
out["zip"]["checkSeconds"] = round(time.time() - t1, 3)

repos = {}
for repo in (r"F:\workspace\pi-mobile", r"F:\workspace\pi-mobile\pipocket"):
    d = {"exists": os.path.isdir(repo)}
    if d["exists"]:
        for key, args in (
            ("head", ["git", "-C", repo, "rev-parse", "HEAD"]),
            ("branch", ["git", "-C", repo, "rev-parse", "--abbrev-ref", "HEAD"]),
            ("statusPorcelain", ["git", "-C", repo, "status", "--porcelain=v1"]),
        ):
            r = subprocess.run(args, capture_output=True, text=True, timeout=120)
            d[key] = r.stdout.strip() if key != "statusPorcelain" else r.stdout.strip().splitlines()
    repos[repo] = d
out["repos"] = repos

delivery = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers"
out["deliveryParent"] = {"path": delivery, "exists": os.path.isdir(delivery)}
if os.path.isdir(delivery):
    out["deliveryParent"]["items"] = sorted(os.listdir(delivery))
target = os.path.join(delivery, "DS4-after-lead16-R1")
out["deliveryTarget"] = {"path": target, "exists": os.path.isdir(target)}
if os.path.isdir(target):
    out["deliveryTarget"]["items"] = sorted(os.listdir(target))

outpath = os.path.join(checks_dir, "inputs-verify.json")
with open(outpath, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("WROTE", outpath)
print("CANDIDATE", out["candidate"])
print("ZIP", json.dumps({k: out["zip"][k] for k in ("memberCount", "fileMemberCount", "dirMemberCount", "testzipBadMember", "unsafeCount")}, ensure_ascii=False))
print("NAMES_SAMPLE", json.dumps(out["zip"]["namesSample"], ensure_ascii=False))
print("INTERNAL", json.dumps(out["zip"]["internal"], ensure_ascii=False, indent=1))
print("ENGINE_MANIFEST", json.dumps(out["zip"].get("engineManifestContent"), ensure_ascii=False))
print("REPOS", json.dumps(out["repos"], ensure_ascii=False, indent=1))
print("DELIVERY", json.dumps({"parent": out["deliveryParent"], "target": out["deliveryTarget"]}, ensure_ascii=False))
