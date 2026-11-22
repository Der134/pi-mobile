import hashlib
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

root = Path(__file__).parent
dest = Path('D:/PiAndroidDispatch/pi-1.5-r1-review-20261106')
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
if dest.exists():
    raise ValueError('Refusing to overwrite an existing review delivery')
for item in json.loads((root/'PROMPT-SOURCES.json').read_text(encoding='utf-8')):
    if sha(Path(item['path']))!=item['sha256']:
        raise ValueError('Prior prompt input changed')
for i in range(1,7):
    text = (root/f'DS{i}.md').read_text(encoding='utf-8')
    if text.count('## 共用执行规范（本提示词已完整包含）')!=1:
        raise ValueError('Common block count differs')
    if 'D:/PiAndroidTemp/workspaces' not in text or dest.as_posix()+f'/Run-DS{i}.cmd' not in text:
        raise ValueError('Current D execution entry missing')
    if re.search(r'C:[\\/][^\n]*(?:TEMP|Temp)|自己新建的系统\s*TEMP',text):
        raise ValueError('Old temporary directive remains')
payload = [p.name for p in root.iterdir() if p.is_file() and p.suffix in ['.md','.json','.ps1','.patch','.log','.cmd']
           and p.name not in ['SHA256.json','DELIVERY.json','PROGRESS-CHANGES.json']]
payload += ['Verify-Environment.py','repro-ds3-r1b.py']
dest.mkdir(parents=True)
for name in payload:
    shutil.copyfile(root/name,dest/name)
runs=[]
for i in range(1,7):
    args=['cmd.exe','/d','/c',str(dest/f'Run-DS{i}.cmd'),sys.executable,'-X','utf8','-B',str(dest/'Verify-Environment.py')]
    result=subprocess.run(args,capture_output=True,text=True,encoding='utf-8')
    runs.append({'worker':i,'argv':args,'exitCode':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
    if result.returncode:
        raise ValueError('D entry failed: '+str(i))
(root/'ENV-RUNS.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
shutil.copyfile(root/'ENV-RUNS.json',dest/'ENV-RUNS.json')
payload=sorted(set(payload+['ENV-RUNS.json']))
files={name:sha(root/name) for name in payload}
manifest={'algorithm':'SHA256','fileCount':len(files),'excludes':['SHA256.json'],'files':files}
(root/'SHA256.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
shutil.copyfile(root/'SHA256.json',dest/'SHA256.json')
for _ in range(2):
    for name,value in files.items():
        if sha(root/name)!=value or sha(dest/name)!=value:
            raise ValueError('F/D hash mismatch: '+name)
archive=dest.parent/'pi-1.5-r1-review-20261106.zip'
if archive.exists():
    raise ValueError('Refusing to overwrite existing ZIP')
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for name in payload+['SHA256.json']:
        z.write(dest/name,name)
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:
        raise ValueError('ZIP integrity failed')
    for name,value in files.items():
        if hashlib.sha256(z.read(name)).hexdigest()!=value:
            raise ValueError('ZIP member mismatch')
delivery={'directory':str(dest),'archive':str(archive),'archiveBytes':archive.stat().st_size,'archiveSha256':sha(archive),
          'manifestSha256':sha(dest/'SHA256.json'),'payloadFiles':len(files),'zipMembers':len(files)+1,
          'F_D_doubleRead':'MATCH','zipIntegrity':'PASS','scope':'Review/dispatch and entry checks, not App/device acceptance'}
if sha(archive)!=delivery['archiveSha256']:
    raise ValueError('ZIP second read mismatch')
(root/'DELIVERY.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(delivery,ensure_ascii=False,indent=2))
