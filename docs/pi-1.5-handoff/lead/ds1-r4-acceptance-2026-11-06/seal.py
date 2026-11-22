from pathlib import Path
import hashlib,json,shutil,subprocess,sys,zipfile
root=Path(__file__).parent
dest=Path('D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106')
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
if dest.exists():raise ValueError('Receipt destination already exists')
identity=json.loads((root/'IDENTITIES.json').read_text())
if sha(root/'files/entry/Run-IsolatedHostCase.ps1')!=identity['leaderEntrySha256']:raise ValueError('Entry identity changed')
fault=json.loads((root/'checks/RUN-GATES-FAULT-R4.json').read_text(encoding='utf-8-sig'))
real=json.loads((root/'checks/RUN-GATES-REAL-R4.json').read_text(encoding='utf-8-sig'))
kill=json.loads((root/'checks/KILL-ON-CLOSE-R4.json').read_text(encoding='utf-8-sig'))['killOnClose']
for d,case_count,check_count in ((fault,15,59),(real,7,23)):
    if not d['ok'] or d['failures'] or len(d['cases'])!=case_count or len(d['checks'])!=check_count or d['entrySha256']!=identity['leaderEntrySha256']:
        raise ValueError('Regression evidence does not match current entry')
if not kill['ok'] or len(kill['checks'])!=6 or kill['entrySha256']!=identity['leaderEntrySha256']:raise ValueError('Kill proof missing')
added={'files/scripts/Get-DS1ResidualCandidates.ps1':sha(root/'files/scripts/Get-DS1ResidualCandidates.ps1')}
(root/'ADDED-FILES.json').write_text(json.dumps(added,indent=2)+'\n',encoding='utf8')
required=['README.md','REVIEW.md','REPLAY.md','DS1.md','DS5.md','DS-R-followup.md','IDENTITIES.json','INPUT-VERIFY.json','FIXES.json','ADDED-FILES.json',
 'ACL-NOTE.json','KNOWN-ATTEMPTS.json','CLEANUP.json','ARCHIVE-CHECKS.json','RUN-CHECKS.json','PREPARE-CHECKS.json','PART-B-ADAPTATION.json','IO-FAILURE-CHECK.json',
 'Run-DS5.cmd','Run-DS-R.cmd','Verify-Environment.py','test-small-fixes.ps1','check-io-block.ps1','run-info-io-test.ps1','adapted-partB.ps1']
required += [p.name for p in root.glob('fix-*.patch')]
required += [p.relative_to(root).as_posix() for folder in ('files','checks','logs') for p in (root/folder).rglob('*') if p.is_file()]
dest.mkdir(parents=True)
for rel in required:
    (dest/rel).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/rel,dest/rel)
env=[]
for worker in ('DS5','DS-R'):
    args=['cmd.exe','/d','/c',str(dest/('Run-'+worker+'.cmd')),sys.executable,'-X','utf8','-B',str(dest/'Verify-Environment.py')]
    r=subprocess.run(args,capture_output=True,text=True,encoding='utf8')
    env.append({'worker':worker,'argv':args,'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
    if r.returncode:raise ValueError('Scoped entry environment mismatch')
(root/'ENTRY-VERIFY.json').write_text(json.dumps(env,indent=2)+'\n',encoding='utf8')
shutil.copyfile(root/'ENTRY-VERIFY.json',dest/'ENTRY-VERIFY.json');required.append('ENTRY-VERIFY.json')
files={rel:sha(root/rel) for rel in sorted(set(required))}
(root/'SHA256.json').write_text(json.dumps({'algorithm':'SHA256','fileCount':len(files),'excludes':['SHA256.json'],'files':files},indent=2)+'\n',encoding='utf8')
shutil.copyfile(root/'SHA256.json',dest/'SHA256.json')
for reading in range(2):
    for rel,value in files.items():
        if sha(root/rel)!=value or sha(dest/rel)!=value:raise ValueError('F/D mismatch')
archive=dest.parent/(dest.name+'.zip')
if archive.exists():raise ValueError('Archive exists')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for rel in [*files,'SHA256.json']:z.write(dest/rel,rel)
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:raise ValueError('ZIP corrupt')
    for rel,value in files.items():
        if hashlib.sha256(z.read(rel)).hexdigest()!=value:raise ValueError('ZIP member mismatch')
delivery={'directory':str(dest),'archive':str(archive),'archiveBytes':archive.stat().st_size,'archiveSha256':sha(archive),
 'manifestSha256':sha(dest/'SHA256.json'),'listedFiles':len(files),'zipMembers':len(files)+1,'F_D_doubleRead':'MATCH','zipIntegrity':'PASS','entryRuns':2,
 'acceptedScope':'Host, all-runs-Job-required single-case scheduler; not Android, full suite, performance or release',
 'leaderEntrySha256':identity['leaderEntrySha256']}
if sha(archive)!=delivery['archiveSha256']:raise ValueError('ZIP changed on second read')
(root/'DELIVERY.json').write_text(json.dumps(delivery,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(dest.parent/(dest.name+'-DELIVERY.json')).write_bytes((root/'DELIVERY.json').read_bytes())
print(json.dumps(delivery,ensure_ascii=False,indent=2))
