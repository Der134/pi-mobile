
import hashlib, json, tarfile, os
TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
PI = os.path.join(TEMP, "src/app/assets/engine/pi.tgz")
t = tarfile.open(PI, "r:gz")
out = {}
for rel in ("pi-apk/dist/bundle/cli.js", "pi-apk/package.json"):
    for x in t.getmembers():
        if x.isfile() and x.name == rel:
            b = t.extractfile(x).read()
            out[rel] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
print(json.dumps(out, indent=1))
