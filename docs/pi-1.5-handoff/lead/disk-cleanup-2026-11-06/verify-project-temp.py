import os,sys,json,tempfile,subprocess,pathlib,datetime
sys.stdout.reconfigure(encoding="utf-8")
expected=pathlib.Path(r"D:\PiAndroidTemp\temp").resolve()
workspace=pathlib.Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]).resolve()
with tempfile.TemporaryDirectory(prefix="piandroid-env-check-") as p:
    runtime={"at":datetime.datetime.now().astimezone().isoformat(),"TEMP":os.environ.get("TEMP"),"TMP":os.environ.get("TMP"),"TMPDIR":os.environ.get("TMPDIR"),"pythonGetTempDir":tempfile.gettempdir(),"createdDirectory":p,"workspaceRoot":str(workspace)}
    assert pathlib.Path(p).resolve().parent==expected
    f=pathlib.Path(p)/"write-check.txt";f.write_text("Pi Android temporary directory verification\n",encoding="utf-8");assert f.read_text(encoding="utf-8").startswith("Pi Android")
    nr=subprocess.run(["node","-e","process.stdout.write(JSON.stringify({temp:require('os').tmpdir(),workspace:process.env.PI_ANDROID_WORKSPACE_ROOT}))"],capture_output=True,text=True,check=True)
    runtime["node"]=json.loads(nr.stdout)
    assert pathlib.Path(runtime["node"]["temp"]).resolve()==expected
    pr=subprocess.run(["powershell","-NoProfile","-Command","[IO.Path]::GetTempPath()"],capture_output=True,text=True,check=True)
    runtime["powershellChildTemp"]=pr.stdout.strip()
    assert pathlib.Path(runtime["powershellChildTemp"]).resolve()==expected
    result=runtime
result["probeRemoved"]=not pathlib.Path(p).exists()
assert result["probeRemoved"]
with tempfile.TemporaryDirectory(prefix="piandroid-workspace-check-",dir=workspace) as w:
    result["workspaceProbe"]=w
    assert pathlib.Path(w).resolve().parent==workspace
result["workspaceProbeRemoved"]=not pathlib.Path(w).exists()
out=pathlib.Path(__file__).with_name("ENV-VERIFY.json")
out.write_text(json.dumps(result,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"kind":"ENV_VERIFIED",**result},ensure_ascii=True),flush=True)
