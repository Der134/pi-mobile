from run import *
import zipfile,datetime
H=SHARED/'docs/pi-1.5-handoff';state=json.loads((OUT/'END-STATE.json').read_text());records=[]
extra=['C3-R2/local-continuation/candidate-before.json','C3-R2/local-continuation/startup-retry-experimental.patch','C2-R4/resume-20261105/lens-android-lsp.patch','C2-R4/resume-20261105/lens-android-lsp2.patch','lead/C1-R2-review/readme-recovery.json']
paths=[SHARED/x['path'] for x in state['inputDrift']]+[H/x for x in extra]
for p in paths:
 data=p.read_bytes();q=OUT/'inputs-end'/p.relative_to(SHARED);q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(data)
 records.append({'path':p.relative_to(SHARED).as_posix(),'archivedPath':q.relative_to(OUT).as_posix(),'sha256':digest(q),'bytes':len(data),'sameOnSecondRead':digest(p)==digest(q)})
z=H/'C3-R2/local-continuation/candidate-source.zip'
with zipfile.ZipFile(z) as f:
 data=f.read('app/lib/chat_reducer.dart')
old=hashlib.sha256(data).hexdigest();current=digest(ROOT/'baseline/app/lib/chat_reducer.dart')
assert old=='426bf156e8ccffff887f5683caa9752fdf7148a6bc3a28bb09d184de3183d1c9' and old!=current
save('INPUT-DRIFT-COMPARISON.json',{'timeUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'observedDrift':state['inputDrift'],'currentSnapshots':records,'C3Candidate':{'archiveSha256':digest(z),'file':'app/lib/chat_reducer.dart','sha256':old,'C1R3Sha256':current,'same':False},'conclusion':'C3 local-continuation candidate reducer precedes C1-R2 delta. Its reported APK/device cases do not validate final C1-R3 product. Current C2 Android lens patches are independent and excluded. Four non-core evidence files changed; no writer attribution; no missing old README claim.'})
print('input drift read back; C3 archived reducer differs from final candidate')
