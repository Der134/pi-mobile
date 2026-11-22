from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

root=Path(__file__).parent
delivery=json.loads((root/'DELIVERY.json').read_text(encoding='utf8'))
dest=Path(delivery['directory']);archive=Path(delivery['archive'])
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
manifest=json.loads((dest/'SHA256.json').read_text(encoding='utf8'))
if sha(dest/'SHA256.json')!=delivery['manifestSha256']:raise ValueError('Final manifest changed')
for repeat in range(2):
    for rel,value in manifest['files'].items():
        if sha(root/rel)!=value or sha(dest/rel)!=value:raise ValueError('Final byte drift: '+rel)
    if sha(archive)!=delivery['archiveSha256']:raise ValueError('Final ZIP drift')
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:raise ValueError('Final ZIP invalid')
    for rel,value in manifest['files'].items():
        if hashlib.sha256(z.read(rel)).hexdigest()!=value:raise ValueError('Final ZIP member drift')
entry='F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
def git(repo,*args):
    r=subprocess.run(['cmd.exe','/d','/c',entry,'git','-C',str(repo),*args],capture_output=True,text=True,encoding='utf8')
    if r.returncode:raise ValueError(r.stderr)
    return r.stdout
project=Path('F:/workspace/pi-mobile')
repos=[]
for repo in (project,project/'pipocket'):
    status=git(repo,'status','--porcelain=v1','--untracked-files=all')
    repos.append({'repository':str(repo),'HEAD':git(repo,'rev-parse','HEAD').strip(),
     'currentStatusLines':len(status.splitlines()),'currentStatusSha256':hashlib.sha256(status.encode()).hexdigest(),
     'scope':'Current readout only; concurrent worker changes are not attributed to this review'})
paths=git(project,'ls-files','--','pipocket').splitlines()
if paths:raise ValueError('Root repository unexpectedly tracks pipocket paths')
record={'scope':'Final package delivery bytes and current repository boundaries, not App/runtime/device acceptance',
 'listedFiles':len(manifest['files']),'F_D_doubleRead':'MATCH','zipMembersVerified':len(manifest['files'])+1,
 'archiveSha256':delivery['archiveSha256'],'rootTrackedPipocketPaths':len(paths),'repositories':repos,
 'productWritesByThisReview':False,'deviceOperationsByThisReview':0,'realModelCallsByThisReview':0}
(root/'FINAL-READOUT.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(record,ensure_ascii=False,indent=2))
