# -*- coding: utf-8 -*-
import os, json, hashlib, tarfile, subprocess
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
D5 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
WORK = os.path.join(ROOT,"work"); os.makedirs(WORK,exist_ok=True)
NODE = r"D:/Programs/nodejs/node.exe"
res={}
# extract cli.js + npm-cli.js from apk tars
def extract_member(tar_path, suffix, out_name):
    with tarfile.open(tar_path,"r:gz") as t:
        for m in t:
            if m.isfile() and m.name.endswith(suffix):
                data=t.extractfile(m).read()
                open(os.path.join(WORK,out_name),"wb").write(data)
                return m.name, hashlib.sha256(data).hexdigest(), len(data)
    return None,None,None
res["piCli"]=extract_member(os.path.join(WORK,"apk-pi.tgz"),"/dist/bundle/cli.js","cli.js")
res["npmCli"]=extract_member(os.path.join(WORK,"apk-npm.tgz"),"npm/bin/npm-cli.js","npm-cli.js")
# extension versions + partition
ext={}
with tarfile.open(os.path.join(WORK,"apk-npm.tgz"),"r:gz") as t:
    files=dirs=extf=extd=0
    for m in t:
        n=m.name
        if n=="npm": continue
        if n.startswith("npm/pipocket-extensions/"):
            if m.isdir(): extd+=1
            elif m.isfile(): extf+=1
        else:
            if m.isdir(): dirs+=1
            elif m.isfile(): files+=1
        if m.isfile() and n.endswith("/package.json") and n.startswith("npm/pipocket-extensions/node_modules/"):
            parts=n.split("/")
            if len(parts)==5:  # npm / pipocket-extensions / node_modules / pkg / package.json  (scoped pkgs need len 6)
                try:
                    j=json.loads(t.extractfile(m).read().decode())
                    if j.get("name") in ("@juicesharp/rpiv-ask-user-question","@juicesharp/rpiv-todo","pi-lens","pi-powerline-footer","pi-subagents","pi-web-access"):
                        ext[j["name"]]=j.get("version")
                except Exception: pass
            elif len(parts)==6 and parts[3].startswith("@"):
                try:
                    j=json.loads(t.extractfile(m).read().decode())
                    if j.get("name") in ("@juicesharp/rpiv-ask-user-question","@juicesharp/rpiv-todo","pi-lens","pi-powerline-footer","pi-subagents","pi-web-access"):
                        ext[j["name"]]=j.get("version")
                except Exception: pass
res["npmPartition"]={"extFiles":extf,"extDirs":extd,"extEntries":extf+extd,"restFiles":files,"restDirs":dirs,"restEntries":files+dirs,"total":files+dirs+extf+extd}
res["extensions"]=ext
# run host smoke: cli --version/--help, npm --version
home=os.path.join(WORK,"home"); os.makedirs(home,exist_ok=True)
env=dict(os.environ); env.update({"HOME":home,"USERPROFILE":home,"TEMP":os.path.join(WORK,"tmp"),"TMP":os.path.join(WORK,"tmp"),"TMPDIR":os.path.join(WORK,"tmp")})
os.makedirs(env["TEMP"],exist_ok=True)
def run(args, cwd):
    try:
        p=subprocess.run(args,cwd=cwd,capture_output=True,text=True,timeout=120,env=env)
        return {"argv":args,"cwd":cwd,"exit":p.returncode,"stdout":p.stdout[:500],"stderr":p.stderr[:300]}
    except Exception as e:
        return {"argv":args,"error":repr(e)}
res["cliVersion"]=run([NODE,os.path.abspath(os.path.join(WORK,"cli.js")),"--version"],WORK)
res["cliHelp"]=run([NODE,os.path.abspath(os.path.join(WORK,"cli.js")),"--help"],WORK)
res["npmVersionSmoke"]=run([NODE,os.path.abspath(os.path.join(WORK,"npm-cli.js")),"--version"],WORK)
# evidence summaries
def load(p): return json.load(open(os.path.join(D5,p),encoding="utf-8"))
ev={}
for f in ["checks/REPACK.json","checks/PRECHECK-APK-VERIFY.json","checks/HOST-SMOKE.json","checks/DS4-INCREMENT.json","checks/ASSET-TREE-VERIFY.json","checks/PACKAGE-AND-ENV.json","checks/INPUTS-VERIFY.json","checks/PRECHECK-BUILD.json","checks/RECOVERY-READINESS.json","CHANGED_FILES.json","DELIVERY-VALIDATION.json"]:
    try: ev[f]=load(f)
    except Exception as e: ev[f]={"error":repr(e)}
res["evidenceKeys"]={f:(list(v.keys()) if isinstance(v,dict) else type(v).__name__) for f,v in ev.items()}
# pull high-value fields
def pick(d, keys): return {k:d.get(k) for k in keys if isinstance(d,dict) and k in d}
res["repack"]=pick(ev["checks/REPACK.json"],["baselineReproduction","reproduction","asset16","asset17","deterministicRerun","members","ok","verdict","input"])
res["precheckVerify"]=pick(ev["checks/PRECHECK-APK-VERIFY.json"],["apk","ok","verdict","innerAssets","threeWayBinding","checks"])
res["hostSmoke"]=pick(ev["checks/HOST-SMOKE.json"],["ok","verdict","innerAssetHashes","cliVersion","cliHelp","npmVersion","extensions","memberCounts","network"])
res["ds4Increment"]=pick(ev["checks/DS4-INCREMENT.json"],["ok","verdict","bundle","patches","afterImages","schemaInputs","localModules","build","metafileSha256","byteIdentical"])
res["assetTree"]=pick(ev["checks/ASSET-TREE-VERIFY.json"],["ok","verdict","pi","npm","members","partitions"])
res["cleanup"]=load(os.path.join(D5,"CLEANUP.json"))
json.dump(res,open(os.path.join(ROOT,"logs","54-ds5-smoke.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:9000])
