import hashlib,json,os,pathlib,subprocess,tarfile,uuid
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
archive=out.parent/'matrix/candidate-managed-version-v6/lens-assets.tgz'
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='982189f307474cb06631ad91f6b239f01d26d3de0b581b93b16c33fac6ffdd5a'
task=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('attest-v6-'+uuid.uuid4().hex[:16]);task.mkdir()
root=task/'pipocket-lens-assets';root.mkdir()
with tarfile.open(archive,'r:gz') as t:
    for m in t:
        if not m.isfile(): continue
        if m.name=='package/npm/node_modules/pi-lens/dist/index.js': candidate=t.extractfile(m).read();continue
        if not (m.name.startswith('package/tools/') or m.name=='package/npm/node_modules/pi-lens/package.json'):continue
        rel=pathlib.PurePosixPath(m.name).relative_to('package')
        if '..' in rel.parts or m.issym() or m.islnk():raise ValueError('unsafe member')
        p=root/pathlib.Path(*rel.parts);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read())
assert hashlib.sha256(candidate).hexdigest()=='c0978a19bba10d279895bc1d3915c8a503a4505bc6fec0225874c45d22a93a9a'
text=candidate.decode();helper=text[text.index('// PiPocket: bound to the tool bytes'):text.index('async function verifyToolBinary(')]
needle='if (path.sep === "/" && allowedLinks.length !== 2) return false;'
assert helper.count(needle)==1
helper=helper.replace(needle,'if (allowedLinks.length !== 2) return false;')
mod=root/'npm/node_modules/pi-lens/dist/index.js';mod.parent.mkdir(parents=True);mod.write_text(helper+'\nexport { piPocketVerifiedManagedTool };\n',encoding='utf8')
fake=task/'fake/libast_grep.so';fake.mkdir(parents=True)
links=[root/'tools/node_modules/.bin/ast-grep',root/'tools/node_modules/.bin/sg']
driver=task/'driver.mjs';driver.write_text(r'''import path from 'node:path';
import { pathToFileURL } from 'node:url';
const root=process.argv[2],tools=path.join(root,'tools'),pkg=path.join(root,'npm/node_modules/pi-lens');
process.env.PIPOCKET_LENS_TOOLS_DIR=tools;process.env.PIPOCKET_LENS_PACKAGE_ROOT=pkg;
const mod=await import(pathToFileURL(path.join(pkg,'dist/index.js')).href);
Object.defineProperty(process,'platform',{value:'android'});
console.log(JSON.stringify({accepted:await mod.piPocketVerifiedManagedTool(path.join(tools,'node_modules/.bin/tsc'))}));
''',encoding='utf8')
home=task/'home';home.mkdir();env={'SystemRoot':os.environ['SystemRoot'],'HOME':str(home),'USERPROFILE':str(home),'PI_CODING_AGENT_DIR':str(home),'PI_OFFLINE':'1','TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR'],'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows'}
results=[]
try:
    for count in range(3):
        if count:
            p=subprocess.run(['cmd.exe','/c','mklink','/J',str(links[count-1]),str(fake)],capture_output=True,text=True,encoding='utf8',errors='replace');assert p.returncode==0,(p.stdout,p.stderr)
        p=subprocess.run(['D:/Programs/nodejs/node.exe',str(driver),str(root)],env=env,cwd=task,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=30)
        results.append({'count':count,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr});assert p.returncode==0 and json.loads(p.stdout)['accepted'] is False
finally:
    for link in links:
        if link.exists():
            p=subprocess.run(['cmd.exe','/c','rmdir',str(link)],capture_output=True,text=True);assert p.returncode==0
    assert fake.is_dir()
result={'task':str(task),'results':results,'scope':'real v6 helper with only POSIX path.sep link-count condition forced true on Windows; POSIX identity branch remains untested; directory junction simulates a false file link; no positive Android link test'}
(out/'ATTEST-LINK-V6.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(result,ensure_ascii=False))
