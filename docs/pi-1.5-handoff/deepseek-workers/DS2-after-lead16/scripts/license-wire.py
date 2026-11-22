
import hashlib, json, os, re, time, urllib.request, urllib.error

DELIV = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16"
TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
C2R4 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C2-R4/resume-20261105"
NATIVE = os.path.join(TEMP, "src/app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so")
CRATES_JSON = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/crates.json"
MAP_JSON = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2/licenses/crate-license-map.json"
UN_JSON = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review/upstream-notices.json"
BASE = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R4-review"
OUT = os.path.join(DELIV, "checks/LICENSE-NATIVE-CLOSURE.json")
res = json.load(open(OUT, encoding="utf-8"))
res["steps"]["wireFetch"] = []

def sha_bytes(b): return hashlib.sha256(b).hexdigest()

# 1. fetch upstream license from pinned commit (official raw.githubusercontent.com)
un = json.load(open(UN_JSON, encoding="utf-8"))
for u in un:
    entry = {"crate": u["crate"], "url": u["url"], "status": None, "sha256": None, "bytes": None, "match": None}
    try:
        req = urllib.request.Request(u["url"], headers={"User-Agent": "pipocket-license-audit/1.0"})
        with urllib.request.urlopen(req, timeout=45) as r:
            b = r.read()
        entry.update({"status": r.status, "sha256": sha_bytes(b), "bytes": len(b),
                      "match": sha_bytes(b) == u["sha256"]})
    except urllib.error.HTTPError as e:
        entry.update({"status": e.code, "error": str(e)[:120]})
    except Exception as e:
        entry.update({"status": "ERROR", "error": str(e)[:200]})
    res["steps"]["wireFetch"].append(entry)
    print(u["crate"], entry["status"], entry.get("match"))

with open(OUT, "w", encoding="utf-8") as f: json.dump(res, f, indent=2)
print("wire fetch done:", sum(1 for e in res["steps"]["wireFetch"] if e.get("match")), "/", len(un))
