import json, re, subprocess, sys, time
from pathlib import Path
from urllib.parse import urlsplit
import websocket

ADB = r"D:\Android\sdk\platform-tools\adb.exe"
STATUS_NAMES = ["stopped", "starting", "running", "stopping", "crashed"]
ANDROID = r"C:\Users\12648\AppData\AndroidCLI\android.exe"
import os
SERIAL = os.environ.get("PD_SERIAL", "02888C1205441540")
PKG = os.environ.get("PD_PKG", "com.pipocket.pipoc.leadrecheck.debug")
OUT = Path(r"D:\PiAndroidTemp\workspaces\DS2-r11-20261109-1c08ea")

def adb(*args, timeout=20):
    p = subprocess.run([ADB, "-s", SERIAL, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    if p.returncode:
        raise RuntimeError(("adb", args, p.returncode, p.stderr[-300:]))
    return p.stdout

def foreground():
    out = adb("shell", "dumpsys", "window")
    return next((x.strip() for x in out.splitlines() if "mCurrentFocus=" in x), "")

def screenshot_dims(data):
    import struct
    if data[:8] != bytes([137,80,78,71,13,10,26,10]): raise RuntimeError("not png")
    return struct.unpack(">II", data[16:24])

class VM:
    def __init__(self):
        pid = adb("shell", "pidof", PKG).strip()
        if not pid: raise RuntimeError("app not running")
        self.pid = pid
        m = []
        for _ in range(40):
            try:
                log = adb("logcat", "-d", "--pid", pid, timeout=120)
            except Exception:
                log = ""
            m = re.findall(r"Dart VM service is listening on (http://\S+)", log)
            if m: break
            time.sleep(2)
        if not m: raise RuntimeError("VM service not found in logcat")
        uri = urlsplit(m[-1])
        local = adb("forward", "tcp:0", "tcp:%d" % uri.port).strip()
        self.local = local
        self.ws = websocket.create_connection("ws://127.0.0.1:%s%s/ws" % (local, uri.path.rstrip("/")), timeout=20)
        self.counter = 0
        self.isolate = self.rpc("getVM")["isolates"][0]["id"]
        libs = self.rpc("getIsolate", {"isolateId": self.isolate})["libraries"]
        eng = [v for v in libs if v["uri"].endswith("/engine_service.dart")]
        if len(eng) != 1: raise RuntimeError("engine lib count %d" % len(eng))
        lib = self.get(eng[0]["id"])
        classes = [c for c in lib.get("classes", []) if c.get("name") == "EngineService"]
        if len(classes) != 1: raise RuntimeError("EngineService class count %d" % len(classes))
        self.service = self.rpc("invoke", {"isolateId": self.isolate, "targetId": classes[0]["id"],
                                           "selector": "get:instance", "argumentIds": []})["id"]

    def rpc(self, method, params=None):
        self.counter += 1
        self.ws.send(json.dumps({"jsonrpc": "2.0", "id": self.counter, "method": method, "params": params or {}}))
        while True:
            data = json.loads(self.ws.recv())
            if data.get("id") == self.counter:
                if "error" in data: raise RuntimeError("%s: %s" % (method, data["error"]))
                return data["result"]

    def get(self, ref):
        return self.rpc("getObject", {"isolateId": self.isolate, "objectId": ref})

    def fields(self, ref):
        o = self.get(ref)
        return {f["decl"]["name"].split("@")[0]: f["value"] for f in o.get("fields", [])}

    def scalar(self, ref):
        k = ref.get("kind")
        if k in ("Null", "Bool", "Int", "String"):
            return ref.get("valueAsString")
        cls = (ref.get("class") or {}).get("name")
        if cls == "EngineStatus":
            f = self.fields(ref["id"])
            idx = f.get("index") or f.get("_index")
            raw = idx.get("valueAsString") if idx else None
            return STATUS_NAMES[int(raw)] if raw and raw.isdigit() and int(raw) < len(STATUS_NAMES) else "?"
        return cls

    def refresh_service(self):
        libs = self.rpc("getIsolate", {"isolateId": self.isolate})["libraries"]
        eng = [v for v in libs if v["uri"].endswith("/engine_service.dart")]
        lib = self.get(eng[0]["id"])
        cls = [c for c in lib["classes"] if c.get("name") == "EngineService"]
        self.service = self.rpc("invoke", {"isolateId": self.isolate, "targetId": cls[0]["id"],
                                           "selector": "get:instance", "argumentIds": []})["id"]

    def vm_state(self):
        f = self.fields(self.service)
        if "_lane" not in f:
            self.refresh_service(); f = self.fields(self.service)
        d = {}
        for k in ("_lane", "_effects", "_markerEffects"):
            v = f[k]
            cls = (v.get("class") or {}).get("name")
            if cls == "_Future": d[k] = self.scalar(self.fields(v["id"]).get("_state", {}))
            else: d[k] = self.scalar(v)
        for k in ("_spawns", "_preparations", "_orphans"):
            d[k] = f[k].get("length")
        d["cleanupError"] = self.scalar(self.fields(f["cleanupError"]["id"])["_value"])
        d["foregroundError"] = self.scalar(self.fields(f["foregroundError"]["id"])["_value"])
        d["markerError"] = self.scalar(self.fields(f["markerError"]["id"])["_value"])
        d["status"] = self.scalar(self.fields(f["status"]["id"])["_value"])
        d["lastError"] = self.scalar(self.fields(f["lastError"]["id"])["_value"])
        stopping = f["_stopping"]
        if (stopping.get("class") or {}).get("name") == "_Future":
            d["_stopping"] = self.scalar(self.fields(stopping["id"]).get("_state", {}))
        else:
            d["_stopping"] = None
        cur = f["_current"]
        if cur.get("kind") == "Null":
            d["current"] = None
        else:
            g = self.fields(cur["id"])
            d["current"] = {k: self.scalar(g[k]) for k in
                            ("exitSeen", "exitCode", "cleanupRunning", "cleanupFailed",
                             "auxCleanupUnconfirmed", "rootStartTime", "acceptingRpc", "generationId") if k in g}
            ob = g["ownedBefore"]
            d["current"]["ownedBeforeLen"] = ob.get("length") if ob.get("kind") != "Null" else None
            cf = g.get("cleanupFuture")
            d["current"]["cleanupFuture"] = "null" if (cf or {}).get("kind") == "Null" else self.scalar(self.fields(cf["id"]).get("_state", {}))
        return d

if __name__ == "__main__":
    print("focus:", foreground())
    vm = VM()
    print(json.dumps(vm.vm_state(), ensure_ascii=False, indent=1))
    vm.ws.close()
    adb("forward", "--remove", "tcp:" + vm.local)

