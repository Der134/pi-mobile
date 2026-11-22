
import hashlib, json, tarfile, os
TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
PI = os.path.join(TEMP, "src/app/assets/engine/pi.tgz")
t = tarfile.open(PI, "r:gz")
names = [x.name for x in t.getmembers() if x.isfile()]
print("pi.tgz files:", len(names), "sample:", names[:8])
for rel in names:
    if rel.endswith("dist/bundle/cli.js") or rel.endswith("package.json"):
        b = t.extractfile(rel).read()
        print(rel, len(b), hashlib.sha256(b).hexdigest())
