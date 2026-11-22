import json, subprocess
ADB = r"D:\Android\sdk\platform-tools\adb.exe"
SER = "02888C1205441540"
PKG = "com.pipocket.pipoc.leadrecheck.debug"
BASE = "/data/user/0/%s/files/npm/pipocket-extensions/node_modules" % PKG

def readas(path):
    p = subprocess.run([ADB,"-s",SER,"exec-out","run-as",PKG,"cat",path], capture_output=True, timeout=120)
    return p.stdout

pkgs = ["pi-lens","pi-powerline-footer","pi-subagents","pi-web-access",
        "@juicesharp/rpiv-ask-user-question","@juicesharp/rpiv-todo"]
out = {}
for name in pkgs:
    raw = readas(BASE + "/" + name + "/package.json")
    try:
        data = json.loads(raw.decode("utf-8","replace"))
        out[name] = {"version": data.get("version"), "main": data.get("main"),
                     "pi": data.get("pi") or data.get("pi-package") or None}
    except Exception as e:
        out[name] = {"error": str(e), "bytes": len(raw)}
print(json.dumps(out, indent=2, ensure_ascii=False))
