
import hashlib, json, tarfile, os
TEMP = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672"
MAN = os.path.join(TEMP, "src/app/assets/engine/lens-assets-manifest.json")
PI = os.path.join(TEMP, "src/app/assets/engine/pi.tgz")
NPM = os.path.join(TEMP, "src/app/assets/engine/npm.tgz")
m = json.load(open(MAN, encoding="utf-8"))
want = {
 "lens:npm/node_modules/pi-lens/dist/index.js": m["files"].get("npm/node_modules/pi-lens/dist/index.js"),
 "lens:npm/node_modules/pi-lens/package.json": m["files"].get("npm/node_modules/pi-lens/package.json"),
 "lens:tools/node_modules/typescript/lib/tsserver.js": m["files"].get("tools/node_modules/typescript/lib/tsserver.js"),
 "lens:tools/node_modules/typescript-language-server/package.json": m["files"].get("tools/node_modules/typescript-language-server/package.json"),
}
def member_hash(tgz, rel):
    t = tarfile.open(tgz, "r:gz")
    for x in t.getmembers():
        if x.isfile() and x.name == rel:
            b = t.extractfile(x).read()
            return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    return None
want["pi:pi/dist/bundle/cli.js"] = member_hash(PI, "pi/dist/bundle/cli.js")
want["pi:pi/package.json"] = member_hash(PI, "pi/package.json")
want["npm:npm/bin/npm-cli.js"] = member_hash(NPM, "npm/bin/npm-cli.js")
want["npm:npm/package.json"] = member_hash(NPM, "npm/package.json")
print(json.dumps(want, indent=1))
