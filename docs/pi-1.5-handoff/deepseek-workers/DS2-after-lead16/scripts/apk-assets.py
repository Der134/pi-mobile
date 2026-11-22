
import hashlib, json, os, zipfile
APK = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/APK-ASSETS.json"
z = zipfile.ZipFile(APK)
names = z.namelist()
sel = [n for n in names if "/engine/" in n or n.startswith("assets/") and ("lens" in n or "pi.tgz" in n or "npm.tgz" in n or "manifest" in n)]
res = {"apk": APK, "bytes": os.path.getsize(APK), "zipMembers": len(names), "engineEntries": {}}
def sha(b): return hashlib.sha256(b).hexdigest()
for n in sel:
    if n.endswith("/"): continue
    b = z.read(n)
    res["engineEntries"][n] = {"bytes": len(b), "sha256": sha(b)}
res["apkSha256"] = sha(open(APK,"rb").read())
json.dump(res, open(OUT,"w",encoding="utf-8"), indent=2)
for k,v in res["engineEntries"].items(): print(v["bytes"], v["sha256"], k)
print("apk sha:", res["apkSha256"], "members:", len(names))
