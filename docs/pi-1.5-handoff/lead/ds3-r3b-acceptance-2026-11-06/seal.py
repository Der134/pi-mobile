from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys,zipfile
root=Path(__file__).parent
dest=Path('D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106')
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
if dest.exists():raise ValueError('Refusing to replace prior receipt')
fixed=json.loads((root/'FIXED-INPUTS.json').read_text())
for dep in fixed['readOnlyDependencies']:
    if sha(Path(dep['path']))!=dep['sha256']:raise ValueError('Cross-package input changed')
identity=json.loads((root/'SCRIPT-IDENTITIES.json').read_text())
for rel,value in identity['scriptFiles'].items():
    if sha(root/'accepted-scripts'/rel)!=value:raise ValueError('Accepted script changed')
final=json.loads((root/'independent-replay/checks/FINAL-CHECKS.json').read_text(encoding='utf8'))
if not final['allPassed'] or final['delivery']['seal']['mode']!='sealed' or final['delivery']['seal']['manifestSha256']!=identity['authorManifestSha256']:
    raise ValueError('Replay binding mismatch')
ops=''.join(json.dumps(step,ensure_ascii=False)+'\n' for step in final['steps']).replace('\n',os.linesep).encode('utf8')
if (root/'independent-replay/OPERATIONS.jsonl').read_bytes()!=ops:raise ValueError('Operations are not exact replay steps')
binding={'authorSealedReplay':True,'exitGates':8,'semanticGates':9,'operationsReconstructedFromFinalStepsByteMatch':True,
 'authorTestsTree':identity['authorTestsTreeSha256'],'leaderOverlayTestsTree':identity['leaderOverlayTestsTreeSha256'],
 'scope':'Original final author bytes ran all eight gates; one-file leader overlay ran targeted helper faults and full metadata HTTP only'}
(root/'EVIDENCE-BINDING.json').write_text(json.dumps(binding,indent=2)+'\n',encoding='utf8')
files=['README.md','REVIEW.md','DS3.md','DS5.md','DS6.md','DS-R-followup.md','DS6-RUNBOOK-R3.md','SCRIPT-IDENTITIES.json','FIXED-INPUTS.json',
 'INPUT-VERIFY.json','CORRECTION.json','FIX-CHECKS.json','FIX-HTTP-RESULT.json','REPLAY-RUN.json','REPLAY.stdout.txt','REPLAY.stderr.txt',
 'CLEANUP.json','ARCHIVE-CHECKS.json','EVIDENCE-BINDING.json','leader-tests-exception.patch','check-negative-helper.cjs',
 'Run-DS5.cmd','Run-DS6.cmd','Run-DS-R.cmd','Verify-Environment.py','independent-replay/OPERATIONS.jsonl']
summaries=['FINAL-CHECKS.json','repro-r1b.json','repro-r3.json','negatives-37.json','cli-suite-r3.json','real-request-contract.json',
 'metadata/run1/metadata-check.json','equivalence/run1/equivalence.json']
files += ['independent-replay/checks/'+p for p in summaries]
files += [p.relative_to(root).as_posix() for directory in ('accepted-scripts','accepted-fixtures','files','fix-logs') for p in (root/directory).rglob('*') if p.is_file()]
dest.mkdir(parents=True)
for rel in files:
    (dest/rel).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/rel,dest/rel)
checks=[]
for worker in ('DS5','DS6','DS-R'):
    args=['cmd.exe','/d','/c',str(dest/('Run-'+worker+'.cmd')),sys.executable,'-X','utf8','-B',str(dest/'Verify-Environment.py')]
    r=subprocess.run(args,capture_output=True,text=True,encoding='utf8')
    checks.append({'worker':worker,'argv':args,'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
    if r.returncode:raise ValueError('Entry environment failed')
(root/'ENTRY-VERIFY.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf8')
shutil.copyfile(root/'ENTRY-VERIFY.json',dest/'ENTRY-VERIFY.json');files.append('ENTRY-VERIFY.json')
values={rel:sha(root/rel) for rel in sorted(set(files))}
(root/'SHA256.json').write_text(json.dumps({'algorithm':'SHA256','fileCount':len(values),'excludes':['SHA256.json'],'files':values},indent=2)+'\n',encoding='utf8')
shutil.copyfile(root/'SHA256.json',dest/'SHA256.json')
for reading in range(2):
    for rel,value in values.items():
        if sha(root/rel)!=value or sha(dest/rel)!=value:raise ValueError('Final byte drift')
archive=dest.parent/(dest.name+'.zip')
if archive.exists():raise ValueError('Archive already exists')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for rel in [*values,'SHA256.json']:z.write(dest/rel,rel)
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:raise ValueError('Invalid ZIP')
    for rel,value in values.items():
        if hashlib.sha256(z.read(rel)).hexdigest()!=value:raise ValueError('ZIP member mismatch')
d={'directory':str(dest),'archive':str(archive),'archiveBytes':archive.stat().st_size,'archiveSha256':sha(archive),
 'manifestSha256':sha(dest/'SHA256.json'),'listedFiles':len(values),'zipMembers':len(values)+1,'F_D_doubleRead':'MATCH','zipIntegrity':'PASS','environmentEntries':3,
 'acceptedScope':'Host test tooling and controlled HTTP/verifier contract only; device input scripts ready, device outcomes still UNKNOWN'}
if sha(archive)!=d['archiveSha256']:raise ValueError('ZIP changed on reread')
(root/'DELIVERY.json').write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
(dest.parent/(dest.name+'-DELIVERY.json')).write_bytes((root/'DELIVERY.json').read_bytes())
print(json.dumps(d,indent=2))
