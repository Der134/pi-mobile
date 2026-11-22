import hashlib,json,os,pathlib,subprocess,tarfile,uuid
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
archive=out.parent/'matrix/candidate-managed-version-v4/lens-assets.tgz'
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='739887bef2413bf36e5d02b849bda4010b64c53c62b45a09b7d75aca99d689fb'
task=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('attest-link-'+uuid.uuid4().hex[:16]);task.mkdir()
root=task/'pipocket-lens-assets';root.mkdir();candidate=None
with tarfile.open(archive,'r:gz') as t:
    for m in t:
        if not m.isfile():continue
        if m.name=='package/npm/node_modules/pi-lens/dist/index.js':candidate=t.extractfile(m).read();continue
        if not (m.name.startswith('package/tools/') or m.name=='package/npm/node_modules/pi-lens/package.json'):continue
        rel=pathlib.PurePosixPath(m.name).relative_to('package')
        if '..' in rel.parts or m.issym() or m.islnk():raise ValueError('unsafe asset member')
        path=root/pathlib.Path(*rel.parts);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(t.extractfile(m).read())
assert hashlib.sha256(candidate).hexdigest()=='ad6014cbb7475da835d6d389a2454cdd3aab388a73f46a4a381cd505d4a8cb27'
text=candidate.decode('utf8');start=text.index('// PiPocket: bound to the tool bytes');end=text.index('async function verifyToolBinary(',start)
helper=text[start:end];mod=root/'npm/node_modules/pi-lens/dist/index.js';mod.parent.mkdir(parents=True);mod.write_text(helper+'\nexport { piPocketVerifiedManagedTool };\n',encoding='utf8')
fake=task/'fake/libast_grep.so';fake.mkdir(parents=True)
links=[root/'tools/node_modules/.bin/ast-grep',root/'tools/node_modules/.bin/sg']
commands=[]
try:
    for link in links:
        args=['cmd.exe','/c','mklink','/J',str(link),str(fake)]
        p=subprocess.run(args,capture_output=True,text=True,encoding='utf8',errors='replace')
        commands.append({'args':args,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
        if p.returncode:raise RuntimeError('could not create isolated junction')
    driver=task/'driver.mjs';driver.write_text(r'''import path from 'node:path';
import fs from 'node:fs';
import { pathToFileURL } from 'node:url';
const root=process.argv[2],tools=path.join(root,'tools'),pkg=path.join(root,'npm/node_modules/pi-lens');
process.env.PIPOCKET_LENS_TOOLS_DIR=tools;process.env.PIPOCKET_LENS_PACKAGE_ROOT=pkg;
const mod=await import(pathToFileURL(path.join(pkg,'dist/index.js')).href);
Object.defineProperty(process,'platform',{value:'android'});
const accepted=await mod.piPocketVerifiedManagedTool(path.join(tools,'node_modules/.bin/tsc'));
const links=['ast-grep','sg'].map(name=>{const p=path.join(tools,'node_modules/.bin',name);return {path:p,target:fs.readlinkSync(p),targetIsDirectory:fs.statSync(p).isDirectory()}});
console.log(JSON.stringify({accepted,links}));
''',encoding='utf8')
    home=task/'home';home.mkdir()
    env={'SystemRoot':os.environ['SystemRoot'],'HOME':str(home),'USERPROFILE':str(home),'PI_CODING_AGENT_DIR':str(home),'PI_OFFLINE':'1',
         'TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR'],'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows'}
    args=['D:/Programs/nodejs/node.exe',str(driver),str(root)]
    p=subprocess.run(args,env=env,cwd=task,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=30)
    result={'candidateSha256':hashlib.sha256(candidate).hexdigest(),'helperSha256':hashlib.sha256(helper.encode()).hexdigest(),
            'task':str(task),'commands':commands,'args':args,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,
            'scope':'exact extracted helper; simulated Android platform on Windows; POSIX-only root/UID guard not exercised; directory junction substitutes file symlink to test link-target predicate'}
    (out/'ATTEST-LINK-V4.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False))
finally:
    for link in links:
        if link.exists():
            p=subprocess.run(['cmd.exe','/c','rmdir',str(link)],capture_output=True,text=True)
            if p.returncode:raise RuntimeError('owned junction cleanup failed')
    if not fake.is_dir():raise RuntimeError('fake target disappeared during link cleanup')
