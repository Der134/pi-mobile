from pathlib import Path
import os,uuid,subprocess,json,tarfile
base=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06')
root=base/'probe-app/files/pipocket-lens-assets'
index=root/'npm/node_modules/pi-lens/dist/index.js'
lead=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix')
source=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/lens-source/package/npm/node_modules/pi-lens/dist/index.js')
candidate=base/'shortcircuit-candidate.js'
home=base/('unmanaged-home-'+uuid.uuid4().hex);home.mkdir()
script=base/'unmanaged-probe.cjs'
script.write_text(r'''const cp=require('node:child_process'),mod=require('node:module');let calls=[];const start=cp.spawn;cp.spawn=function(cmd,args,...rest){calls.push({cmd,args});return start.call(this,cmd,args,...rest)};mod.syncBuiltinESMExports();(async()=>{const m=await import(require('node:url').pathToFileURL(process.argv[2]).href);m.init_installer();const ok=await m.verifyToolBinary(process.execPath,undefined,undefined,10000,['--version']);process.stdout.write(JSON.stringify({platform:process.platform,execPath:process.execPath,ok,calls})+'\n')})().catch(e=>{process.stderr.write(e.stack+'\n');process.exitCode=1});''',encoding='utf8')
env=os.environ.copy();env.update(HOME=str(home),USERPROFILE=str(home),APPDATA=str(home),LOCALAPPDATA=str(home),PI_CODING_AGENT_DIR=str(home/'agent'),PIPOCKET_LENS_TOOLS_DIR=str(root/'tools'),PIPOCKET_LENS_PACKAGE_ROOT=str(root/'npm/node_modules/pi-lens'),PI_LENS_DISABLE_TOOL_INSTALL='1',PI_LENS_HOME=str(home/'lens'))
results={}
for label,data in [('original',source.read_bytes()),('candidate',candidate.read_bytes())]:
    index.write_bytes(data+b'\nexport { verifyToolBinary, init_installer };\n')
    p=subprocess.run(['node',str(script),str(index)],cwd=home,env=env,capture_output=True,text=True,timeout=30)
    results[label]={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr[-3000:]}
    print(label,p.returncode,p.stdout,p.stderr[-400:])
    if p.returncode!=0: raise RuntimeError('probe failed')
    entry=json.loads(p.stdout.strip().splitlines()[-1]);checks=[x for x in entry['calls'] if x['cmd']==entry['execPath'] and x['args']==['--version']];assert entry['platform']=='win32' and entry['ok'] and len(checks)==1
(base/'unmanaged-results.json').write_text(json.dumps(results,indent=2),encoding='utf8')
