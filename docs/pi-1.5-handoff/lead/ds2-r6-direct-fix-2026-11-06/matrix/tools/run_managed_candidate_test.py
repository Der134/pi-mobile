from pathlib import Path
import io,os,tarfile,zipfile,shutil,subprocess,hashlib,json,uuid
base=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06')
apk=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk')
root=base/'probe-app'/'files'/'pipocket-lens-assets'
if not root.exists():
    with zipfile.ZipFile(apk) as z:
        t=z.read('assets/flutter_assets/assets/engine/lens-assets.tgz')
    with tarfile.open(fileobj=io.BytesIO(t),mode='r:gz') as tar:
        tar.extractall(base/'probe-extract',filter='data')
    shutil.move(base/'probe-extract'/'package',root)
index=root/'npm/node_modules/pi-lens/dist/index.js'
original=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/lens-source/package/npm/node_modules/pi-lens/dist/index.js').read_bytes()
assert hashlib.sha256(original).hexdigest()=='686c2aa950fabde708be278b8f05a7f66230b12430cc571f6b5a579f804558c9'
candidate=(base/'shortcircuit-candidate.js').read_text(encoding='utf8')
testexport='\nexport { getToolPath, ensureTool, init_installer, getLastEnsureResolutionSource, getInstallAttempt, getInstallFailureReason };\n'
script=base/'probe-test.cjs'
script.write_text(r'''const cp=require('node:child_process');const moduleApi=require('node:module');
let calls=[];const original=cp.spawn;cp.spawn=function(cmd,args,...rest){calls.push({cmd,args});return original.call(this,cmd,args,...rest)};moduleApi.syncBuiltinESMExports();
Object.defineProperty(process,'platform',{value:'android'});
(async()=>{let ticker;try{const m=await import(require('node:url').pathToFileURL(process.argv[2]).href);m.init_installer();const start=Date.now();let ticks=0,maxGap=0,last=start;const rssBefore=process.memoryUsage().rss;ticker=setInterval(()=>{const now=Date.now();maxGap=Math.max(maxGap,now-last);last=now;ticks++},1);const tool=process.argv[3]||'typescript-language-server';if(process.argv[4]==='failure-then-success'){const fs=require('node:fs'),before=fs.readFileSync(process.argv[5]);fs.appendFileSync(process.argv[5],'\n');let rejected=false;try{await m.ensureTool(tool,{allowInstall:false})}catch(e){rejected=/integrity verification failed/.test(e.message)}finally{fs.writeFileSync(process.argv[5],before)}if(!rejected)throw Error('initial corruption was not rejected')};const result=await m.ensureTool(tool,{allowInstall:false});if(process.argv[4]==='tamper-after'){require('node:fs').appendFileSync(process.argv[5],'\n// tamper\n');let rejected=false;try{await m.ensureTool(tool,{allowInstall:false})}catch(e){rejected=/integrity verification failed/.test(e.message)}if(!rejected)throw Error('cached tamper was not rejected')};const source=m.getLastEnsureResolutionSource(tool),attempt=m.getInstallAttempt(tool),failure=m.getInstallFailureReason(tool);if(process.argv[4]==='failure-then-success'&&(source!=='path'||attempt!==undefined||failure!==undefined))throw Error('resolution metadata was not restored');clearInterval(ticker);process.stdout.write(JSON.stringify({ok:true,result,calls,source,attempt,failure,elapsed:Date.now()-start,ticks,maxGap,rssBefore,rssAfter:process.memoryUsage().rss})+'\n');}catch(e){clearInterval(ticker);process.stdout.write(JSON.stringify({ok:false,calls})+'\n');process.stderr.write(e.stack+'\n');process.exitCode=1}})();''',encoding='utf8')
dep=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/runtime-fixtures/pi-tree/pi-apk/node_modules/@earendil-works/pi-tui')
dep_target=root/'npm/node_modules/@earendil-works/pi-tui'
if not dep_target.exists(): shutil.copytree(dep,dep_target)
for src in dep.parents[1].iterdir():
    if not src.is_dir() or src.name.startswith('@'): continue
    dst=root/'npm/node_modules'/src.name
    if not dst.exists(): shutil.copytree(src,dst)
home=base/('probe-home-'+uuid.uuid4().hex)
home.mkdir(exist_ok=True)
env=os.environ.copy();env.update(HOME=str(home),USERPROFILE=str(home),APPDATA=str(home),LOCALAPPDATA=str(home),PI_CODING_AGENT_DIR=str(home/'agent'),PIPOCKET_LENS_TOOLS_DIR=str(root/'tools'),PIPOCKET_LENS_PACKAGE_ROOT=str(root/'npm/node_modules/pi-lens'),PI_LENS_DISABLE_TOOL_INSTALL='1',PI_LENS_HOME=str(home/'lens'))
results={}
for name,data in [('baseline',original.decode('utf8')),('candidate',candidate)]:
    index.write_text(data+testexport,encoding='utf8',newline='\n')
    p=subprocess.run(['node',str(script),str(index)],cwd=home,env=env,capture_output=True,text=True,timeout=90)
    results[name]={'exit':p.returncode,'stdout':p.stdout[-6000:],'stderr':p.stderr[-6000:]}
    print(name,p.returncode,p.stdout[-1000:],p.stderr[-1200:])
target=root/'tools/node_modules/typescript-language-server/package.json'
saved=target.read_bytes()
try:
    for scenario in ['tamper-before','tamper-after','extra-file','failure-then-success']:
        target.write_bytes(saved + (b'\n' if scenario=='tamper-before' else b''))
        extra=root/'tools/node_modules/.bin/package.json'
        if scenario=='extra-file': extra.write_text('{"type":"module"}',encoding='utf8')
        index.write_text(candidate+testexport,encoding='utf8',newline='\n')
        p=subprocess.run(['node',str(script),str(index),'typescript-language-server',scenario,str(target)],cwd=home,env=env,capture_output=True,text=True,timeout=90)
        results[scenario]={'exit':p.returncode,'stdout':p.stdout[-6000:],'stderr':p.stderr[-6000:]}
        print(scenario,p.returncode,p.stdout[-1000:],p.stderr[-1000:])
        if scenario=='extra-file': extra.unlink()
    target.write_bytes(saved)
    p=subprocess.run(['node',str(script),str(index),'typescript'],cwd=home,env=env,capture_output=True,text=True,timeout=90)
    results['typescript']={'exit':p.returncode,'stdout':p.stdout[-6000:],'stderr':p.stderr[-6000:]}
    print('typescript',p.returncode,p.stdout[-1000:],p.stderr[-1000:])
    links=[root/'tools/node_modules/.bin/ast-grep',root/'tools/node_modules/.bin/sg']
    fake=base/'fake-native/libast_grep.so';fake.parent.mkdir(exist_ok=True);fake.write_bytes(b'not-a-real-native-library')
    try:
        for link in links:
            if link.exists() or link.is_symlink(): raise RuntimeError('refuse existing link')
            os.symlink(fake,link)
        for scenario in ['wrong-link-existing','wrong-link-missing']:
            if scenario=='wrong-link-missing': fake.unlink()
            p=subprocess.run(['node',str(script),str(index),'typescript-language-server',scenario,str(target)],cwd=home,env=env,capture_output=True,text=True,timeout=90)
            results[scenario]={'exit':p.returncode,'stdout':p.stdout[-6000:],'stderr':p.stderr[-6000:]}
            print(scenario,p.returncode,p.stdout[-1000:],p.stderr[-1000:])
    except OSError as e:
        results['symlink-test']={'status':'UNAVAILABLE','error':str(e)}
        print('symlink test unavailable',e)
    finally:
        for link in links:
            if link.is_symlink(): link.unlink()
finally: target.write_bytes(saved)
(base/'managed-candidate-results.json').write_text(json.dumps(results,indent=2),encoding='utf8')
