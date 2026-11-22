from pathlib import Path
import io,tarfile,json,subprocess,os,uuid
base=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06')
root=base/'probe-app/files/pipocket-lens-assets'
lead=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix')
v4=lead/'candidate-managed-version-v4/lens-assets.tgz'
with tarfile.open(v4,'r:gz') as t:
    old=t.extractfile('package/npm/node_modules/pi-lens/dist/index.js').read()
new=(base/'shortcircuit-candidate.js').read_bytes()
index=root/'npm/node_modules/pi-lens/dist/index.js'
with tarfile.open(v4,'r:gz') as t:
    toolnames=[m.name for m in t if m.isfile() and m.name.startswith('package/tools/')]
first=root/toolnames[0].removeprefix('package/')
before=first.read_bytes()
home=base/('race-home-'+uuid.uuid4().hex);home.mkdir()
script=base/'probe-race.cjs'
script.write_text(r'''const fs=require('node:fs'),cp=require('node:child_process'),mod=require('node:module');let calls=[];const spawn=cp.spawn;cp.spawn=function(c,a,...r){calls.push({c,a});return spawn.call(this,c,a,...r)};mod.syncBuiltinESMExports();Object.defineProperty(process,'platform',{value:'android'});
(async()=>{const victim=process.argv[3],saved=fs.readFileSync(victim),open=fs.promises.open;let seen=false,changed=false;try{const m=await import(require('node:url').pathToFileURL(process.argv[2]).href);m.init_installer();fs.promises.open=async function(name,...args){const n=String(name);if(n===victim)seen=true;else if(seen&&!changed&&n.includes('node_modules')){fs.appendFileSync(victim,'\n# concurrent write');changed=true}return open.call(this,name,...args)};let result,error;try{result=await m.ensureTool('typescript-language-server',{allowInstall:false})}catch(e){error=e.message}process.stdout.write(JSON.stringify({seen,changed,result:result||null,error:error||null,calls})+'\n')}finally{fs.promises.open=open;fs.writeFileSync(victim,saved)}})().catch(e=>{process.stderr.write(e.stack+'\n');process.exitCode=1});''',encoding='utf8')
env=os.environ.copy();env.update(HOME=str(home),USERPROFILE=str(home),APPDATA=str(home),LOCALAPPDATA=str(home),PI_CODING_AGENT_DIR=str(home/'agent'),PIPOCKET_LENS_TOOLS_DIR=str(root/'tools'),PIPOCKET_LENS_PACKAGE_ROOT=str(root/'npm/node_modules/pi-lens'),PI_LENS_DISABLE_TOOL_INSTALL='1',PI_LENS_HOME=str(home/'lens'))
out={}
try:
  for label,data in [('v4-before',old),('v6-after',new)]:
    index.write_bytes(data+b'\nexport { ensureTool, init_installer };\n')
    p=subprocess.run(['node',str(script),str(index),str(first)],cwd=home,env=env,capture_output=True,text=True,timeout=90)
    assert first.read_bytes()==before
    out[label]={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr[-4000:]}
    print(label,p.returncode,p.stdout,p.stderr[-1000:])
finally: first.write_bytes(before)
(base/'managed-race-results.json').write_text(json.dumps(out,indent=2),encoding='utf8')
