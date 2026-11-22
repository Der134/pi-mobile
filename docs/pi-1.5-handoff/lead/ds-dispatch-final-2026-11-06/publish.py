import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

root = Path(__file__).parent
dest = Path('D:/PiAndroidDispatch/pi-1.5-final-20261106')
def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
payload = ['README.md','BUILD.md','DS2-RECEIPT.md','INPUTS.json','Verify-Environment.py',
           'tests-host-fresh-budget.patch','tests-host-first-save-budget.patch','TEST-PATCH-VERIFY.json']
payload += [f'DS{i}.md' for i in range(1,7)] + [f'Run-DS{i}.cmd' for i in range(1,7)]
checks = []
for i in range(1,7):
    body = (root/f'DS{i}.md').read_text(encoding='utf-8')
    required = ['D:/PiAndroidTemp/workspaces', 'D:/PiAndroidTemp/temp', f'Run-DS{i}.cmd', 'Use-ProjectTemp.cmd', 'FACT', 'UNKNOWN']
    if any(word not in body for word in required):
        raise ValueError('Missing D environment or status rule: DS'+str(i))
    if body.count('## 共用执行规范（本提示词已完整包含）') != 1:
        raise ValueError('Common block not exactly once: DS'+str(i))
    if re.search(r'C:[\\/][^\n]*(?:[Tt]emp|[Tt][Mm][Pp])|自有系统\s*TEMP|自己新建的系统\s*TEMP|(?<![A-Za-z0-9_/\\.-])corrected/', body):
        raise ValueError('Stale active path directive: DS'+str(i))
    checks.append({'worker':f'DS{i}','commonBlocks':1,'requiredDEntryPresent':True,'staleTempDirectiveHits':0})
for item in json.loads((root/'INPUTS.json').read_text(encoding='utf-8'))['sources']:
    if digest(Path(item['source'])) != item['sha256']:
        raise ValueError('Historical prompt input changed: '+item['source'])
if dest.exists():
    raise ValueError('D delivery directory already exists; do not overwrite it: '+str(dest))
dest.mkdir(parents=True)
for name in payload:
    shutil.copyfile(root/name, dest/name)
runs = []
for i in range(1,7):
    argv = ['cmd.exe','/d','/c',str(dest/f'Run-DS{i}.cmd'),sys.executable,'-X','utf8','-B',str(dest/'Verify-Environment.py')]
    result = subprocess.run(argv,capture_output=True,text=True,encoding='utf-8')
    runs.append({'worker':f'DS{i}','argv':argv,'exitCode':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
    if result.returncode:
        (root/'ENV-RUNS.json').write_text(json.dumps(runs,indent=2)+'\n',encoding='utf-8')
        raise ValueError('D launcher verification failed: DS'+str(i))
(root/'ENV-RUNS.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
shutil.copyfile(root/'ENV-RUNS.json', dest/'ENV-RUNS.json')
payload.append('ENV-RUNS.json')
files = {name:digest(root/name) for name in sorted(payload)}
manifest = {'algorithm':'SHA256','fileCount':len(files),'excludes':['SHA256.json'],'files':files}
(root/'SHA256.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
shutil.copyfile(root/'SHA256.json',dest/'SHA256.json')
for _ in range(2):
    for name,value in files.items():
        if digest(root/name) != value or digest(dest/name) != value:
            raise ValueError('F/D payload mismatch: '+name)
archive = dest.parent/'pi-1.5-final-20261106.zip'
if archive.exists():
    raise ValueError('ZIP already exists; do not overwrite: '+str(archive))
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for name in sorted(payload+['SHA256.json']):
        z.write(dest/name,name)
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:
        raise ValueError('ZIP checksum failure')
    for name,value in files.items():
        if hashlib.sha256(z.read(name)).hexdigest()!=value:
            raise ValueError('ZIP payload mismatch: '+name)
delivery = {'dDirectory':str(dest),'zip':str(archive),'zipBytes':archive.stat().st_size,'zipSha256':digest(archive),
            'manifestSha256':digest(dest/'SHA256.json'),'payloadMembers':len(files),'zipMembers':len(files)+1}
if digest(archive)!=delivery['zipSha256']:
    raise ValueError('ZIP second read mismatch')
(root/'DELIVERY.json').write_text(json.dumps(delivery,indent=2)+'\n',encoding='utf-8')
(root/'PACKAGE-VERIFY.json').write_text(json.dumps({'promptChecks':checks,'F_D_doubleRead':'MATCH',
    'zipIntegrity':'PASS','zipMemberHashes':'MATCH','historicalPromptSources':'MATCH',
    'scope':'Prompt/path/entry packaging checks only; no App suites, model requests or device operations'},indent=2)+'\n',encoding='utf-8')
print(json.dumps(delivery,indent=2))
