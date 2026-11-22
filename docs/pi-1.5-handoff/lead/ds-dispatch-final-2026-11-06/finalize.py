"""Finalize our own pending package after the last path corrections; retain v1 ZIP."""
import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path

root = Path(__file__).parent
dest = Path('D:/PiAndroidDispatch/pi-1.5-final-20261106')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
old_delivery = json.loads((root/'DELIVERY.json').read_text(encoding='utf-8'))
old_manifest = json.loads((dest/'SHA256.json').read_text(encoding='utf-8'))
if digest(dest/'SHA256.json') != old_delivery['manifestSha256']:
    raise ValueError('Unexpected old manifest identity')
for name,value in old_manifest['files'].items():
    if digest(dest/name)!=value:
        raise ValueError('D file changed before our update: '+name)
checks=[]
for i in range(1,7):
    body=(root/f'DS{i}.md').read_text(encoding='utf-8')
    for token in ['corrected/','REVIEW.md','SCHEMA-DECISION.md','CORRECTIONS.json','HANDOFF-VERIFY.json']:
        if re.search(r'(?<![A-Za-z0-9_/\\.-])'+re.escape(token),body):
            raise ValueError('Unresolved relative evidence reference in DS'+str(i)+': '+token)
    if re.search(r'C:[\\/][^\n]*(?:Temp|TEMP)|自有系统\s*TEMP|自己新建的系统\s*TEMP',body):
        raise ValueError('Stale temporary path in DS'+str(i))
    if body.count('## 共用执行规范（本提示词已完整包含）')!=1:
        raise ValueError('Common block count differs')
    if f'Run-DS{i}.cmd' not in body or 'D:/PiAndroidTemp/workspaces' not in body:
        raise ValueError('D entry missing')
    checks.append({'worker':f'DS{i}','unresolvedRelativeEvidence':0,'staleTempDirectiveHits':0,'commonBlocks':1})
files={name:digest(root/name) for name in sorted(old_manifest['files'])}
changes=[]
for name,value in files.items():
    if value!=old_manifest['files'][name]:
        changes.append({'file':name,'before':old_manifest['files'][name],'after':value})
    shutil.copyfile(root/name,dest/name)
manifest={'algorithm':'SHA256','fileCount':len(files),'excludes':['SHA256.json'],'files':files}
(root/'SHA256.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
shutil.copyfile(root/'SHA256.json',dest/'SHA256.json')
for _ in range(2):
    for name,value in files.items():
        if digest(root/name)!=value or digest(dest/name)!=value:
            raise ValueError('Final double read mismatch: '+name)
archive=dest.parent/'pi-1.5-final-20261106-r2.zip'
if archive.exists():
    raise ValueError('Revision archive exists')
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for name in sorted(list(files)+['SHA256.json']):
        z.write(dest/name,name)
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:
        raise ValueError('ZIP integrity error')
    for name,value in files.items():
        if hashlib.sha256(z.read(name)).hexdigest()!=value:
            raise ValueError('ZIP member mismatch')
delivery={'dDirectory':str(dest),'zip':str(archive),'zipBytes':archive.stat().st_size,'zipSha256':digest(archive),
          'manifestSha256':digest(dest/'SHA256.json'),'payloadMembers':len(files),'zipMembers':len(files)+1,
          'supersedes':old_delivery,'reason':'Final audit fixed evidence references immediately adjacent to Chinese text; v1 ZIP retained.'}
if digest(archive)!=delivery['zipSha256']:
    raise ValueError('ZIP second read mismatch')
(root/'DELIVERY.json').write_text(json.dumps(delivery,indent=2)+'\n',encoding='utf-8')
(root/'PACKAGE-VERIFY.json').write_text(json.dumps({'promptChecks':checks,'F_D_doubleRead':'MATCH','zipIntegrity':'PASS',
    'zipMemberHashes':'MATCH','payloadChanges':changes,'scope':'Prompt and package verification only; runtime ENV-RUNS unchanged'},indent=2)+'\n',encoding='utf-8')
print(json.dumps(delivery,indent=2))
