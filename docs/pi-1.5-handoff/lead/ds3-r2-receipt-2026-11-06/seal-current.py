"""Publish a unique current D-drive dispatch and verify its actual bytes."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile

root=Path(__file__).parent
dest=Path('D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2')
archive=dest.parent/(dest.name+'.zip')
def sha(p):
    with Path(p).open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def dump(p,v):
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if dest.exists() or archive.exists():
    raise ValueError('Refusing to overwrite a previous D delivery')
for x in json.loads((root/'PROMPT-SOURCES.json').read_text(encoding='utf-8')):
    if sha(x['path'])!=x['sha256']:
        raise ValueError('Prior prompt input changed: '+x['path'])
for i in range(1,7):
    t=(root/f'DS{i}.md').read_text(encoding='utf-8')
    if t.count('## 共用执行规范（本提示词已完整包含）')!=1:
        raise ValueError('Common execution block missing or duplicated')
    current=dest.as_posix()+f'/Run-DS{i}.cmd'
    if current not in t or 'D:/PiAndroidTemp/workspaces' not in t:
        raise ValueError('Current D entry missing')
    other=re.findall(r'D:/PiAndroidDispatch/[^\s`]+',t)
    if any(not v.startswith(dest.as_posix()+'/') for v in other):
        raise ValueError('Old dispatch execution path remains')
    if re.search(r'C:[\\/][^\n]*(?:Temp|TEMP)',t):
        raise ValueError('Old C temporary path remains')
    if '本派发包也作为耐久只读输入' not in t:
        raise ValueError('Package immutability directive missing')
checks={}
for rel in ('run-safe-build-corrected.py','build/run-safe-build-corrected.py','Verify-Environment.py'):
    compile((root/rel).read_text(encoding='utf-8'),str(root/rel),'exec')
checks['pythonParse']='PASS'
if (root/'run-safe-build-corrected.py').read_bytes()!=(root/'build/run-safe-build-corrected.py').read_bytes():
    raise ValueError('Build runner copies differ')
if sha(root/'run-safe-build-corrected.py')!=json.loads((root/'DS4-PREFLIGHT-CHECK.json').read_text())['candidateSha256']:
    raise ValueError('Preflight evidence does not bind current candidate')
fixed=json.loads((root/'FIXED-INPUTS.json').read_text(encoding='utf8'))
r=fixed['DS4acceptedRuntime']
runtime=Path(r['directory'])/r['archive']
if sha(runtime)!=r['sha256']:
    raise ValueError('Accepted runtime identity changed')
with zipfile.ZipFile(runtime) as z:
    if z.testzip() is not None or len(z.namelist())!=82 or len(set(z.namelist()))!=82:
        raise ValueError('Accepted runtime archive invalid')
checks['acceptedRuntime']={'path':str(runtime),'sha256':sha(runtime),'members':82,'zipIntegrity':'PASS'}
patches={
 'patches/product-source-schema-documents.patch':'4fc5d6dcf952d4d0f7a098ce0c6113d00d7be138319a31585eaa53e99292d58c',
 'patches/product-runtime-modules-schema-documents.patch':'631391a701051cf95a5147ad9703fdefbcc68827698f58a02af65b7c5898e3fc'}
checks['acceptedDS4Patches']=[]
for rel,value in patches.items():
    p=Path(r['directory'])/rel
    if sha(p)!=value: raise ValueError('Accepted DS4 patch identity changed')
    checks['acceptedDS4Patches'].append({'path':str(p),'sha256':value})
dump(root/'BUNDLE-CHECKS.json',checks)

payload=[f'DS{i}.md' for i in range(1,7)]+[f'Run-DS{i}.cmd' for i in range(1,7)]+[
 'README.md','REVIEW.md','DS1-REVIEW.md','Verify-Environment.py',
 'INPUT-VERIFY.json','FIXED-INPUTS.json','PROMPT-SOURCES.json','BUNDLE-CHECKS.json',
 'DS1-CORRECTION.json','DS1-job-result-gates.patch','Run-IsolatedHostCase-job-gate-fix.ps1',
 'check-job-gates.ps1','check-handshake.ps1','JOB-GATES-CHECK.json','HANDSHAKE-CHECK.json',
 'DS2-0001-app-lens_assets-tools-symlinks.patch','DS2-0002-app-engine_service-heap.patch',
 'DART-CORRECTIONS.json','DS2-ARTIFACT-AUDIT.json',
 'DS4-PREFLIGHT-CHECK.json','DS4-preflight-inputs.patch','DS4-ERRATA.json',
 'DS4-sdk-assertion.patch','DS4-SDK-ASSERTION-CHECK.json','check-sdk-assertion.cjs',
 'run-safe-build-corrected.py','build/run-safe-build-corrected.py',
 'build/build-current-runtime-bundle.mjs','build/official-oauth-load.ts',
 'WORKSPACE.json','CLEANUP.json']

payload += ['DS3-INPUT-VERIFY.json','PREVIOUS-REVIEW.md','METADATA-REVIEW.md',
            'CORRECTION.json','DS3-repro-owned-directory.patch','repro_r2-corrected.py']
independent=[]
expected_seals={'independent-code':'b0fab56f1a37fc9f90ca76b9d370515909c17476b7a43d62e8481c06d441f333',
               'independent-tests':'786a660812c0372d7427646d70dbe04142605b245a8ca0c27cbe33938fe0857c'}
for name,expected in expected_seals.items():
    d=root/name
    if sha(d/'SHA256.json')!=expected:raise ValueError('Independent review seal changed: '+name)
    m=json.loads((d/'SHA256.json').read_text(encoding='utf8'))
    for reading in range(2):
        for rel,row in m['files'].items():
            p=(d/rel).resolve();p.relative_to(d.resolve())
            value=row['sha256'] if isinstance(row,dict) else row
            if sha(p)!=value:raise ValueError('Independent review byte mismatch: '+rel)
    actual={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file()}
    excluded=set(m.get('excludes',['SHA256.json']))
    if actual-set(m['files'])-excluded:raise ValueError('Unexpected review files')
    independent.append({'directory':name,'manifestSha256':expected,'listed':len(m['files']),'actual':len(actual),'doubleRead':'MATCH'})
    payload += [name+'/'+rel for rel in sorted(actual)]
dump(root/'INDEPENDENT-VERIFY.json',independent)
payload.append('INDEPENDENT-VERIFY.json')
dest.mkdir(parents=True)
for rel in payload:
    (dest/rel).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/rel,dest/rel)
entry_checks=[]
for i in range(1,7):
    args=['cmd.exe','/d','/c',str(dest/f'Run-DS{i}.cmd'),sys.executable,'-X','utf8','-B',str(dest/'Verify-Environment.py')]
    result=subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
    entry_checks.append({'worker':f'DS{i}','argv':args,'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
    if result.returncode: raise ValueError('D execution entry failed: DS'+str(i))
dump(root/'ENTRY-CHECKS.json',entry_checks)
shutil.copyfile(root/'ENTRY-CHECKS.json',dest/'ENTRY-CHECKS.json')
payload.append('ENTRY-CHECKS.json')
files={rel:sha(root/rel) for rel in sorted(payload)}
dump(root/'SHA256.json',{'algorithm':'SHA256','fileCount':len(files),'excludes':['SHA256.json'],'files':files})
shutil.copyfile(root/'SHA256.json',dest/'SHA256.json')
for n in range(2):
    for rel,value in files.items():
        if sha(root/rel)!=value or sha(dest/rel)!=value:
            raise ValueError('F/D byte mismatch: '+rel)
    actual={p.relative_to(dest).as_posix() for p in dest.rglob('*') if p.is_file()}
    if actual!=set(files)|{'SHA256.json'}: raise ValueError('D payload contains unexpected files')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for rel in sorted(files): z.write(dest/rel,rel)
    z.write(dest/'SHA256.json','SHA256.json')
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None: raise ValueError('ZIP corrupt')
    for rel,value in files.items():
        if hashlib.sha256(z.read(rel)).hexdigest()!=value: raise ValueError('ZIP member hash mismatch')
    if hashlib.sha256(z.read('SHA256.json')).hexdigest()!=sha(dest/'SHA256.json'):
        raise ValueError('ZIP manifest hash mismatch')
delivery={'directory':str(dest),'archive':str(archive),'archiveBytes':archive.stat().st_size,
 'archiveSha256':sha(archive),'manifestSha256':sha(dest/'SHA256.json'),
 'listedFiles':len(files),'actualDirectoryFiles':len(files)+1,'zipMembers':len(files)+1,
 'F_D_doubleRead':'MATCH','zipIntegrity':'PASS','entryEnvRuns':6,
 'scope':'Dispatch and review with bounded small candidate checks; not final App or device acceptance',
 'externalInputs':'Fixed F-drive source, SDK and prior sealed evidence are read-only dependencies'}
if sha(archive)!=delivery['archiveSha256']: raise ValueError('ZIP second-read mismatch')
dump(root/'DELIVERY.json',delivery)
dump(dest.parent/(dest.name+'-DELIVERY.json'),delivery)
print(json.dumps(delivery,ensure_ascii=False,indent=2))
