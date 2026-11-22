import json,re,subprocess,time
from pathlib import Path
from urllib.parse import urlsplit
import websocket

ADB=r"D:\Android\sdk\platform-tools\adb.exe"
PY=r"F:\Program Files\Python314\python.exe"
SERIAL="02888C1205441540"
PKG="com.pipocket.pipoc.leadrecheck.debug"
ROOT=Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b")
OUT=ROOT/"tablet-stop-watch.jsonl"
def adb(*args):
    return subprocess.run([ADB,"-s",SERIAL,*args],check=True,timeout=15,capture_output=True,text=True,encoding="utf-8",errors="replace").stdout.strip()
pid=adb("shell","pidof",PKG)
lines=adb("logcat","-d","--pid",pid)
matches=re.findall(r"Dart VM service is listening on (http://\S+)",lines)
if not matches: raise RuntimeError("Target VM service unavailable")
uri=urlsplit(matches[-1]); local=adb("forward","tcp:0",f"tcp:{uri.port}")
try:
    ws=websocket.create_connection(f"ws://127.0.0.1:{local}{uri.path}ws",timeout=15)
    counter=0
    def rpc(method,params=None):
        global counter
        counter+=1
        ws.send(json.dumps({"jsonrpc":"2.0","id":counter,"method":method,"params":params or {}}))
        while True:
            data=json.loads(ws.recv())
            if data.get("id")==counter:
                if "error" in data: raise RuntimeError(f"{method}: {data['error']}")
                return data["result"]
    isolates=rpc("getVM").get("isolates",[])
    if len(isolates)!=1: raise RuntimeError("unexpected isolate count")
    iso=isolates[0]["id"]
    def get(ref):
        return rpc("getObject",{"isolateId":iso,"objectId":ref})
    def fields(ref):
        o=get(ref)
        return {f["decl"]["name"].split("@")[0]:f["value"] for f in o.get("fields",[])}
    details=rpc("getIsolate",{"isolateId":iso})
    libs=[v for v in details["libraries"] if v["uri"].endswith("/engine_service.dart")]
    if len(libs)!=1: raise RuntimeError("engine library count incorrect")
    lib=get(libs[0]["id"])
    classes=[v for v in lib.get("classes",[]) if v.get("name")=="EngineService"]
    if len(classes)!=1: raise RuntimeError("engine class missing")
    service=rpc("invoke",{"isolateId":iso,"targetId":classes[0]["id"],"selector":"get:instance","argumentIds":[]})["id"]
    def scalar(ref):
        return ref.get("valueAsString") if ref.get("kind") in ("Null","Bool","Int","String") else ref.get("class",{}).get("name")
    def state():
        f=fields(service); d={}
        for k in ["_lane","_effects","_markerEffects","_stopping"]:
            v=f[k]; d[k]=scalar(v)
            if v.get("class",{}).get("name")=="_Future":
                x=fields(v["id"]); d[k]=scalar(x.get("_state",{}))
        for k in ["_spawns","_preparations","_orphans"]:
            d[k]=f[k].get("length")
        for k in ["cleanupError","foregroundError"]:
            d[k]=scalar(fields(f[k]["id"])["_value"])
        cur=f["_current"]
        if cur.get("kind")=="Null":
            d["current"]=None
        else:
            g=fields(cur["id"])
            d["current"]={k:scalar(g[k]) for k in ["exitSeen","exitCode","cleanupRunning","cleanupFailed","auxCleanupUnconfirmed","rootStartTime","ownedBefore"]}
            if g["ownedBefore"].get("kind")!="Null":
                d["current"]["ownedBeforeLength"]=g["ownedBefore"].get("length")
            future=g.get("cleanupFuture")
            if future and future.get("class",{}).get("name")=="_Future":
                d["current"]["cleanupFutureState"]=scalar(fields(future["id"]).get("_state",{}))
        return d
    before=state()
    if before["current"] is None or before["cleanupError"]!="null":
        raise RuntimeError(f"not clean running state: {before}")
    with OUT.open("w",encoding="utf-8") as f:
        f.write(json.dumps({"event":"before","state":before},ensure_ascii=False)+"\n"); f.flush()
        tap=subprocess.run([PY,str(ROOT/"probe_tablet.py"),"停止引擎","tap"],capture_output=True,timeout=40,text=True,encoding="utf-8",errors="replace")
        (ROOT/"tablet-stop-watch-tap.log").write_text(tap.stdout+tap.stderr,encoding="utf-8")
        if tap.returncode or "tapped " not in tap.stdout:
            raise RuntimeError(f"tap failed {tap.returncode}")
        start=time.monotonic()
        f.write(json.dumps({"event":"tap_completed","t":0})+"\n"); f.flush()
        print("stop_tapped",flush=True)
        for i in range(80):
            time.sleep(.2)
            s=state(); elapsed=round(time.monotonic()-start,3)
            f.write(json.dumps({"event":"sample","t":elapsed,"state":s},ensure_ascii=False)+"\n"); f.flush()
            if i % 8==0: print("sample",elapsed,"current",s["current"],"error",s["cleanupError"],flush=True)
            if s["current"] is None and s["cleanupError"]=="null" and elapsed>1: break
    ws.close()
finally:
    adb("forward","--remove",f"tcp:{local}")

