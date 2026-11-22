import hashlib,io,json,os,pathlib,subprocess,tarfile,uuid
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
candidate=pathlib.Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/shortcircuit-candidate.js')
archive=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/artifacts/lens-assets.tgz')
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
candidate_bytes=candidate.read_bytes();assert hashlib.sha256(candidate_bytes).hexdigest()=='174574bf15bf6a4f26bbad57a76d40d5130e683b0024167e2eb0b87d955b272c'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7'
task=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('attest-probe-'+uuid.uuid4().hex[:16]);task.mkdir()
root=task/'pipocket-lens-assets';root.mkdir()
with tarfile.open(archive,'r:gz') as t:
    for m in t:
        if not m.isfile():continue
        if not (m.name.startswith('package/tools/') or m.name=='package/npm/node_modules/pi-lens/package.json'):continue
        rel=pathlib.PurePosixPath(m.name).relative_to('package')
        if '..' in rel.parts or m.issym() or m.islnk():raise ValueError('unsafe asset member')
        path=root/pathlib.Path(*rel.parts);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(t.extractfile(m).read())
text=candidate_bytes.decode('utf8');start=text.index('// PiPocket: bound to the tool bytes');end=text.index('async function verifyToolBinary(',start)
helper=text[start:end];mod=root/'npm/node_modules/pi-lens/dist/index.js';mod.parent.mkdir(parents=True);mod.write_text(helper+'\nexport { piPocketVerifiedManagedTool };\n',encoding='utf8')
driver=task/'driver.mjs';driver.write_text(r'''import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';
const root=process.argv[2], tools=path.join(root,'tools'), pkg=path.join(root,'npm/node_modules/pi-lens');
process.env.PIPOCKET_LENS_TOOLS_DIR=tools;
process.env.PIPOCKET_LENS_PACKAGE_ROOT=pkg;
const module=await import(pathToFileURL(path.join(pkg,'dist/index.js')).href);
const shim=path.join(tools,'node_modules/.bin/tsc');
const original=process.platform;
Object.defineProperty(process,'platform',{value:'android'});
const acceptedBefore=await module.piPocketVerifiedManagedTool(shim);
Object.defineProperty(process,'platform',{value:original});
const runBefore=spawnSync(process.execPath,[shim,'--version'],{encoding:'utf8'});
const extra=path.join(tools,'node_modules/.bin/package.json');
fs.writeFileSync(extra,'{"type":"module"}');
Object.defineProperty(process,'platform',{value:'android'});
const acceptedAfter=await module.piPocketVerifiedManagedTool(shim);
Object.defineProperty(process,'platform',{value:original});
const runAfter=spawnSync(process.execPath,[shim,'--version'],{encoding:'utf8'});
console.log(JSON.stringify({acceptedBefore,acceptedAfter,runBefore:{status:runBefore.status,stdout:runBefore.stdout,stderr:runBefore.stderr},runAfter:{status:runAfter.status,stdout:runAfter.stdout,stderr:runAfter.stderr},extra}));
''',encoding='utf8')
home=task/'home';home.mkdir()
env={'SystemRoot':os.environ['SystemRoot'],'HOME':str(home),'USERPROFILE':str(home),'PI_CODING_AGENT_DIR':str(home),'PI_OFFLINE':'1',
     'TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR'],'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows'}
args=['D:/Programs/nodejs/node.exe',str(driver),str(root)]
p=subprocess.run(args,env=env,cwd=task,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=30)
data={'candidateSha256':hashlib.sha256(candidate_bytes).hexdigest(),'archiveSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
      'helperSha256':hashlib.sha256(helper.encode()).hexdigest(),'task':str(task),'args':args,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,
      'scope':'isolated exact extracted helper; process.platform is simulated Android on Windows; actual CLI is real Windows Node and fixed TypeScript files'}
(out/'ATTEST-EXTRA-FILE.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(data,ensure_ascii=False))
