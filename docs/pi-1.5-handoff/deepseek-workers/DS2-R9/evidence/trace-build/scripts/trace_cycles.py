import json,subprocess,time,shutil
from pathlib import Path

ROOT=Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b")
OUT=ROOT/"trace-build"
ADB=r"D:\Android\sdk\platform-tools\adb.exe"
PY=r"F:\Program Files\Python314\python.exe"
SERIAL="02888C1205441540"
PKG="com.pipocket.pipoc.leadrecheck.debug"

def run(*args,timeout=20):
    return subprocess.run([ADB,"-s",SERIAL,*args],capture_output=True,check=True,timeout=timeout,text=True,encoding="utf-8",errors="replace").stdout

def ui(needle="",tap=False):
    cmd=[PY,str(ROOT/"probe_tablet.py")]
    if needle: cmd.append(needle)
    if tap: cmd.append("tap")
    p=subprocess.run(cmd,capture_output=True,timeout=40,text=True,encoding="utf-8",errors="replace")
    if p.returncode: raise RuntimeError(f"UI failed {p.returncode}: {p.stderr[-500:]}")
    value,_=json.JSONDecoder().raw_decode(p.stdout)
    if tap and "tapped " not in p.stdout: raise RuntimeError("tap not acknowledged")
    return [x["label"] for x in value["matches"]]

def wait_for(options,timeout):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        labels=ui("引擎")
        for key in options:
            if any(key in x for x in labels): return key
        time.sleep(2)
    return "TIMEOUT"

def save_ui(cycle,kind):
    for ext in ("png","xml"):
        shutil.copyfile(ROOT/f"tablet-ui-latest.{ext}",OUT/f"cycle-{cycle}-{kind}.{ext}")

def trace():
    pid=run("shell","pidof",PKG).strip()
    return "\n".join(x for x in run("logcat","-d","--pid",pid,timeout=30).splitlines() if "LEADTRACE" in x)+"\n"

records=[]
for i in range(1,5):
    print("cycle",i,"starting",flush=True)
    if wait_for(["引擎已停止"],20)!="引擎已停止": raise RuntimeError("not stopped before cycle")
    ui("启动引擎",True)
    ready=wait_for(["引擎运行中，最近一次连接正常","清理超时"],120)
    if ready!="引擎运行中，最近一次连接正常": raise RuntimeError(f"start did not become ready: {ready}")
    time.sleep(3)
    print("cycle",i,"ready",flush=True)
    ui("停止引擎",True)
    result=wait_for(["引擎已停止","清理超时"],25)
    save_ui(i,"result")
    text=trace()
    (OUT/"tablet-LEADTRACE.log").write_text(text,encoding="utf-8")
    ps=run("shell","ps","-A","-o","USER,PID,PPID,NAME")
    relevant="\n".join(x for x in ps.splitlines() if "u0_a376" in x)
    services=run("shell","dumpsys","activity","services",PKG)
    rec={"cycle":i,"result":result,"processes":relevant,
         "foregroundServicePresent":"EngineForegroundService" in services}
    records.append(rec)
    (OUT/"tablet-stop-cycles.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("cycle",i,"result",result,flush=True)
    if result=="清理超时":
        ui("强制复位",True)
        if wait_for(["引擎已停止"],30)!="引擎已停止": raise RuntimeError("force reset did not restore stop")
    elif result!="引擎已停止":
        raise RuntimeError(f"unknown stop result {result}")
print("cycles complete",flush=True)

