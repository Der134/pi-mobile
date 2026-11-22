import hashlib,io,json,os,pathlib,subprocess,tarfile,uuid,zipfile
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
v3=out.parent/'matrix/candidate-managed-version-v3/lens-assets.tgz'
old=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/artifacts/lens-assets.tgz')
source=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(v3.read_bytes())=='6a1a6382db19c108597e6d2d4939d327da6ffd297feb8412a77acfa6c3a20179'
assert sha(old.read_bytes())=='6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7'
task=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('v3-cache-probe-'+uuid.uuid4().hex[:16]);task.mkdir()
with zipfile.ZipFile(source) as z:pi=z.read('app/assets/engine/pi.tgz')
assert sha(pi)=='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505'
results=[]
for label,archive,expected in [('baseline',old,'686c2aa950fabde708be278b8f05a7f66230b12430cc571f6b5a579f804558c9'),('candidate',v3,'3e4c0bfa6cf5f328e8dbb6858e4e812b1d0da064f6230223230a3451e25a67e1')]:
    root=task/label/'pipocket-lens-assets';root.mkdir(parents=True)
    with tarfile.open(archive,'r:gz') as t:
        for m in t:
            assert m.isfile() and not m.issym() and not m.islnk()
            rel=pathlib.PurePosixPath(m.name).relative_to('package');assert '..' not in rel.parts
            dest=root/pathlib.Path(*rel.parts);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(t.extractfile(m).read())
    with tarfile.open(fileobj=io.BytesIO(pi),mode='r:gz') as t:
        prefix='pi-apk/node_modules/'
        for m in t:
            if not m.isfile() or not m.name.startswith(prefix):continue
            rel=pathlib.PurePosixPath(m.name[len(prefix):]);assert '..' not in rel.parts
            dest=root/'npm/node_modules'/pathlib.Path(*rel.parts)
            if dest.exists():continue
            dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(t.extractfile(m).read())
    index=root/'npm/node_modules/pi-lens/dist/index.js';raw=index.read_bytes();assert sha(raw)==expected
    index.write_bytes(raw+b'\nexport { ensureTool, init_installer, getLastEnsureResolutionSource, getInstallAttempt, noteInstallAttempt };\n')
    driver=task/label/'driver.cjs';driver.write_text(r'''const cp=require('node:child_process'),ma=require('node:module');let calls=[];
const orig=cp.spawn;cp.spawn=function(cmd,args,...rest){calls.push({cmd,args});return orig.call(this,cmd,args,...rest)};ma.syncBuiltinESMExports();
Object.defineProperty(process,'platform',{value:'android'});
(async()=>{const m=await import(require('node:url').pathToFileURL(process.argv[2]).href);m.init_installer();
m.noteInstallAttempt('typescript-language-server','declined','sentinel-from-prior-attempt');
const path=await m.ensureTool('typescript-language-server',{allowInstall:false});
console.log(JSON.stringify({path,calls,source:m.getLastEnsureResolutionSource('typescript-language-server')??null,attempt:m.getInstallAttempt('typescript-language-server')??null}));
})().catch(e=>{console.error(e);process.exitCode=1});''',encoding='utf8')
    home=task/label/'home';home.mkdir();env={'SystemRoot':os.environ['SystemRoot'],'HOME':str(home),'USERPROFILE':str(home),'PI_CODING_AGENT_DIR':str(home),'PI_OFFLINE':'1',
      'TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR'],'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows',
      'PIPOCKET_LENS_TOOLS_DIR':str(root/'tools'),'PIPOCKET_LENS_PACKAGE_ROOT':str(root/'npm/node_modules/pi-lens'),'PI_LENS_DISABLE_TOOL_INSTALL':'1'}
    args=['D:/Programs/nodejs/node.exe',str(driver),str(index)];p=subprocess.run(args,cwd=task/label,env=env,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=35)
    results.append({'case':label,'indexBeforeTestExport':expected,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'args':args})
    if p.returncode:break
report={'root':str(task),'results':results,'scope':'actual bundle ensureTool with test-only exports and child spawn instrumentation; simulated Android on Windows, not Android trust branch'}
(out/'V3-CACHE-SIDE-EFFECTS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False))
