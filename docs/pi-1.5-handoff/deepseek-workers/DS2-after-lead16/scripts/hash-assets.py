
import hashlib, json, os, sys

SRC = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672/src"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/ASSET-HASHES.json"

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

rows = []
for root, dirs, files in os.walk(SRC):
    for name in files:
        p = os.path.join(root, name)
        rel = os.path.relpath(p, SRC).replace("\\", "/")
        st = os.path.getsize(p)
        low = rel.lower()
        if st > 1_000_000 or low.endswith((".tgz", ".so", ".apk", ".dll", ".dylib")) or name in ("engine_manifest.json",):
            rows.append({"path": rel, "bytes": st, "sha256": sha256(p)})

# also hash the three required + explicit lens-related dirs shallow
special = []
for rel in ["app/assets/engine/pi.tgz", "app/assets/engine/npm.tgz", "app/assets/engine/engine_manifest.json"]:
    p = os.path.join(SRC, rel.replace("/", os.sep))
    special.append({"path": rel, "exists": os.path.isfile(p), "bytes": os.path.getsize(p) if os.path.isfile(p) else None, "sha256": sha256(p) if os.path.isfile(p) else None})
res = {"largeOrBinaryFiles": sorted(rows, key=lambda r: -r["bytes"]), "special": special}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps(res["special"], indent=1))
print("--- big files ---")
for r in res["largeOrBinaryFiles"][:40]:
    print(r["bytes"], r["sha256"][:16], r["path"])
print("total matched:", len(rows))
