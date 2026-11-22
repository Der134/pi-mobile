import hashlib,json,subprocess,sys,zipfile
from pathlib import Path
from datetime import datetime,timezone
OUT=Path(__file__).resolve().parent
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
archive=OUT/'evidence/C1-R5-delivery.zip'
assert not archive.exists(),'Final archive exists; do not overwrite historical delivery'
exclude={'SHA256.json','ARCHIVE-MEMBERS.json','FINAL-VERIFY.json','evidence/C1-R5-delivery.zip'}
files=[p for p in sorted(OUT.rglob('*')) if p.is_file() and p.relative_to(OUT).as_posix() not in exclude]
members=[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files]
write('ARCHIVE-MEMBERS.json',members)
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:z.write(p,p.relative_to(OUT).as_posix())
manifest=[]
for p in sorted(OUT.rglob('*')):
    if p.is_file() and p.relative_to(OUT).as_posix() not in {'SHA256.json','FINAL-VERIFY.json'}:
        manifest.append({'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
write('SHA256.json',manifest)
checks=[]
for number in [1,2]:
    proc=subprocess.run([sys.executable,str(OUT/'verify_delivery.py')],capture_output=True,text=True,encoding='utf-8')
    assert proc.returncode==0,(proc.stdout,proc.stderr)
    checks.append({'read':number,'exit':proc.returncode,'result':json.loads(proc.stdout)})
write('FINAL-VERIFY.json',{'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'archive':{'path':'evidence/C1-R5-delivery.zip','bytes':archive.stat().st_size,'sha256':sha(archive),'members':len(members),'zipCRCAndMemberHashesVerified':True},'manifest':{'path':'SHA256.json','sha256':sha(OUT/'SHA256.json'),'entries':len(manifest),'exclusions':['root SHA256.json (self hash)','FINAL-VERIFY.json (records manifest hash after verification)']},'checks':checks,'appProductChanged':False,'newAppChecks':0,'newBuilds':0,'remainingRows':13,'oldRejectedRootsRetried':False,'allRequiredExternalConditionsClosed':False,'cleanup':'CLEANUP.json; Windows new root rejected and retained, Linux absent with deletion attribution UNKNOWN'})
print(json.dumps({'archiveSha256':sha(archive),'archiveBytes':archive.stat().st_size,'manifestEntries':len(manifest),'archiveMembers':len(members),'checks':checks},ensure_ascii=False))
