import hashlib, json, os
from datetime import datetime, timezone, timedelta
from pathlib import Path
DELIV=Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS3-after-lead16')
TZ=timezone(timedelta(hours=8))
def now():
    return datetime.now(TZ).isoformat(timespec='seconds')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''):
            h.update(c)
    return h.hexdigest()
cleanup_path=DELIV/'checks'/'cleanup.json'
cleanup=json.loads(cleanup_path.read_text(encoding='utf8')) if cleanup_path.is_file() else {'outcome':'not-recorded'}
if os.environ.get('SEAL_SKIP_OPS') != '1':
    rows=[
     {'at':now(),'kind':'finalize-begin','cwd':str(DELIV),'exit':0,'note':'generate CHANGED_FILES/INDEX, then non-self-including SHA256; double-read verify after write'},
     {'at':now(),'kind':'host-temp-cleanup','argv':['pwsh','Remove-Item','-LiteralPath',cleanup.get('root',''),'-Recurse','-Force'],'cwd':cleanup.get('cwd',''),'exit':cleanup.get('exit'),'outcome':cleanup.get('outcome'),'logs':[str(cleanup_path)],'note':cleanup.get('note','native method only; denied means stop and record, no bypass')},
     {'at':now(),'kind':'delivery-seal-plan','note':'SHA256.json covers every delivery file except itself; checks/SEAL-VERIFICATION.json is a post-seal attestation covering SHA256.json'},
    ]
    with open(DELIV/'OPERATIONS.jsonl','a',encoding='utf8') as f:
        for row in rows:
            f.write(json.dumps(row,ensure_ascii=False)+'\n')
def role(rel):
    top=rel.split('/')[0]
    if top in ('checks','evidence','tools','patches','device-scripts'): return top
    return 'root-docs'
files=[]
for p in sorted(DELIV.rglob('*')):
    if not p.is_file(): continue
    rel=str(p.relative_to(DELIV)).replace('\\','/')
    if rel in ('SHA256.json','checks/SEAL-VERIFICATION.json','CHANGED_FILES.json','checks/INDEX.json'): continue
    if '__pycache__' in rel: continue
    files.append({'path':rel,'bytes':p.stat().st_size,'sha256':sha(p),'role':role(rel)})
changed={
 'generatedAt':now(),
 'productChanges':[],
 'sharedRepoTestChanges':[],
 'productPatch':'none - FINAL16 app/lib and app/test were not modified; SOURCE-STABILITY 622/622',
 'testPatchInSharedRepo':'none - host harness and device additions live only in this delivery directory',
 'deviceScriptPatch':{'path':'patches/DS3-device-lifecycle-additions.patch','sha256':sha(DELIV/'patches'/'DS3-device-lifecycle-additions.patch'),'appliesTo':'sealed DS3 direct script tree 37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd','addOnly':True,'applyCheck':'pass','afterImageMatch':True,'sealedNegativesAfterApply':{'tests':37,'passed':37}},
 'deliveryFiles':files,
 'deliveryFileCount':len(files),
 'deliveryBytes':sum(r['bytes'] for r in files),
 'generatedAfterList':['CHANGED_FILES.json (this file)','checks/INDEX.json','SHA256.json','checks/SEAL-VERIFICATION.json'],
 'excludedFromThisList':['SHA256.json','checks/SEAL-VERIFICATION.json (post-seal attestation)'],
}
(DELIV/'CHANGED_FILES.json').write_text(json.dumps(changed,indent=2,ensure_ascii=False),encoding='utf8',newline='')
def load(p):
    try: return json.loads(Path(p).read_text(encoding='utf8'))
    except Exception as e: return {'error':repr(e)}
sealed=load(DELIV/'checks'/'sealed-direct-scripts.json')
patch=load(DELIV/'checks'/'device-script-additions.json')
index={
 'generatedAt':now(),
 'checks':{
   'source-extraction':load(DELIV/'checks'/'source-extraction.json'),
   'sealed-direct-scripts':{k:sealed.get(k) for k in ('archiveSha256','archiveMembers','zipTestBadMember','unsafeMembers','extractedMembersChecked','memberHashMatches','memberHashUnknown','memberHashMismatch','negativesExit','deliveryCopyFiles')},
   'device-script-additions':{k:patch.get(k) for k in ('patch','patchSha256','patchBytes','addOnly','entries','applyCheckExit','applyExit','afterImage','patchedNegativesExit','patchedNegatives')},
   'evidence-credential-scan':{k:load(DELIV/'checks'/'evidence-credential-scan.json').get(k) for k in ('evidenceFilesScanned','evidenceBytes','credentialPatternHits','largeRawWire')},
   'facts-for-report':{'note':'raw extraction of the numbers quoted in REPORT.md; source of truth is each evidence directory'},
   'cleanup':cleanup,
   'sha256':{'algorithm':'sha256','manifest':'SHA256.json','selfIncluding':False},
 },
 'evidenceDirs':{},
}
for d in sorted((DELIV/'evidence').iterdir()):
    if d.is_dir():
        fs=[p for p in d.rglob('*') if p.is_file()]
        index['evidenceDirs'][d.name]={'files':len(fs),'bytes':sum(p.stat().st_size for p in fs)}
(DELIV/'checks'/'INDEX.json').write_text(json.dumps(index,indent=2,ensure_ascii=False),encoding='utf8',newline='')
all_files=[]
for p in sorted(DELIV.rglob('*')):
    if not p.is_file(): continue
    rel=str(p.relative_to(DELIV)).replace('\\','/')
    if rel in ('SHA256.json','checks/SEAL-VERIFICATION.json'): continue
    if '__pycache__' in rel: continue
    all_files.append((rel,p))
manifest={
 'algorithm':'sha256','generatedAt':now(),'root':str(DELIV),
 'selfIncluding':False,'excludes':['SHA256.json','checks/SEAL-VERIFICATION.json'],
 'fileCount':len(all_files),'totalBytes':sum(p.stat().st_size for _,p in all_files),
 'files':{rel:sha(p) for rel,p in all_files},
}
(DELIV/'SHA256.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='')
raw1=(DELIV/'SHA256.json').read_bytes()
raw2=(DELIV/'SHA256.json').read_bytes()
stable=raw1==raw2
parsed=json.loads(raw1.decode('utf8'))
mismatch=[]; missing=[]
for rel,expect in parsed['files'].items():
    p=DELIV/rel
    if not p.is_file(): missing.append(rel); continue
    got=sha(p)
    if got!=expect: mismatch.append({'path':rel,'expected':expect,'actual':got})
seal={
 'at':now(),'manifest':'SHA256.json','manifestSha256':hashlib.sha256(raw1).hexdigest(),
 'manifestBytes':len(raw1),'doubleReadStable':stable,'filesVerified':len(parsed['files']),
 'mismatches':mismatch,'missing':missing,
 'postSealFiles':['checks/SEAL-VERIFICATION.json (this attestation; not covered by SHA256.json by design)'],
 'verdict':'PASS' if stable and not mismatch and not missing else 'FAIL',
}
(DELIV/'checks'/'SEAL-VERIFICATION.json').write_text(json.dumps(seal,indent=2,ensure_ascii=False),encoding='utf8',newline='')
print(json.dumps({'fileCount':manifest['fileCount'],'totalBytes':manifest['totalBytes'],
 'manifestSha256':seal['manifestSha256'],'doubleReadStable':stable,'mismatches':mismatch[:5],
 'missing':missing[:5],'verdict':seal['verdict'],'operationsRows':sum(1 for _ in open(DELIV/'OPERATIONS.jsonl',encoding='utf8'))},indent=1))