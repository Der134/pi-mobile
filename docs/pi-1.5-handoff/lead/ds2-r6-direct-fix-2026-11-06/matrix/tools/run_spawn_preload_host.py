from pathlib import Path
import subprocess,uuid,os,json,hashlib
base=Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])
root=base/('spawn-preload-host-'+uuid.uuid4().hex)
root.mkdir()
folder=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/spawn-preload')
p=subprocess.run(['node',str(folder/'host-test.cjs'),str(root)],cwd=root,capture_output=True,text=True,timeout=30)
out={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'taskRoot':str(root),
     'inputs':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in [folder/'preload.cjs',folder/'trace-core.cjs',folder/'host-test.cjs']}}
target=folder/'HOST-TEST-v2.json'
assert not target.exists()
target.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print(json.dumps(out,ensure_ascii=True))
raise SystemExit(p.returncode)
