from pathlib import Path
import hashlib,json,tarfile
BASE=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
SOURCES=OUT/'sources'; SOURCES.mkdir(exist_ok=True)
def sha(data): return hashlib.sha256(data).hexdigest()
def load(p): return json.loads(p.read_text(encoding='utf-8'))
selected={
'C1-R4':['REPORT.md','COVERAGE-ROWS.json','INCREMENT-52.json','evidence/telemetry-official.json','evidence/error-body-official.json','evidence/provider-error-heap.json','evidence/error-heap-details-pi.json','evidence/pi-whole-diagnostic-heap.json','evidence/error-heap-radius.json','scripts/telemetry-official.mjs','scripts/error-body.mjs','scripts/provider-heap.mjs','scripts/error-heap.mjs','scripts/error-heap-details.mjs','scripts/pi-whole-heap.mjs','archives/pi-official.tgz'],
'C1-R4/followup-20261105-a1dca478':['REPORT.md','scripts/diagnostic-lifetime.mjs']+[f'lifetime-{mode}/{f}' for mode in ['whole','details','none'] for f in ['result.json','transport.json']],
'lead/C1-R4-review':['REVIEW.md','REMAINING-15.md']+[f'replay/lifetime-{mode}/{f}' for mode in ['whole','details','none'] for f in ['result.json','transport.json']]}
checks=[]
for root,paths in selected.items():
 manifest=BASE/root/'SHA256.json'; raw=manifest.read_bytes(); checks.append({'path':str(manifest.relative_to(BASE)).replace('\\','/'),'bytes':len(raw),'sha256':sha(raw),'manifestSelfHashOnly':True})
 entries={r['path'].replace('\\','/'):r for r in load(manifest)}
 for rel in paths:
  p=BASE/root/rel; data=p.read_bytes(); expected=entries.get(rel); actual={'bytes':len(data),'sha256':sha(data)}
  ok=expected is not None and actual['bytes']==expected['bytes'] and actual['sha256']==expected['sha256']; assert ok,(root,rel,expected,actual)
  checks.append({'path':str(p.relative_to(BASE)).replace('\\','/'),**actual,'manifest':str(manifest.relative_to(BASE)).replace('\\','/'),'matchesManifest':ok})
archive=BASE/'C1-R4/archives/pi-official.tgz'
source_paths=['packages/ai/CHANGELOG.md','packages/ai/src/utils/text.ts','packages/ai/src/utils/error-body.ts','packages/ai/src/utils/diagnostics.ts','packages/ai/src/telemetry.ts','packages/ai/src/api/pi-messages.ts','packages/ai/src/api/mistral-conversations.ts','packages/ai/src/providers/radius-config.ts','packages/ai/test/telemetry.test.ts','packages/ai/test/error-body.test.ts']
source_records=[]
with tarfile.open(archive) as t:
 for p in source_paths:
  member='pi-f9a26365568127461c47a07a37dcb42c140a3ac5/'+p; data=t.extractfile(member).read(); dest=SOURCES/'official'/p; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
  source_records.append({'archive':'C1-R4/archives/pi-official.tgz','member':member,'output':str(dest.relative_to(OUT)).replace('\\','/'),'bytes':len(data),'sha256':sha(data)})
asset=BASE/'W3/candidate/app/assets/engine/pi.tgz'; raw=asset.read_bytes(); assert sha(raw)=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
checks.append({'path':str(asset.relative_to(BASE)).replace('\\','/'),'bytes':len(raw),'sha256':sha(raw),'matchesFixedW3Asset':True})
with tarfile.open(asset) as t:
 for p in ['utils/text.js','utils/error-body.js','utils/diagnostics.js','telemetry.js','api/pi-messages.js','api/mistral-conversations.js','providers/radius-config.js']:
  member='pi-apk/node_modules/@earendil-works/pi-ai/dist/'+p; data=t.extractfile(member).read(); dest=SOURCES/'bundled-dist'/p; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
  source_records.append({'archive':str(asset.relative_to(BASE)).replace('\\','/'),'member':member,'output':str(dest.relative_to(OUT)).replace('\\','/'),'bytes':len(data),'sha256':sha(data)})
(OUT/'INPUTS-SHA256.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(OUT/'SOURCE-MEMBERS.json').write_text(json.dumps(source_records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'inputRecords':len(checks),'manifestMemberChecks':sum(x.get('matchesManifest',False) for x in checks),'sourceMembers':len(source_records),'newHTTP':0,'newGC':0,'productChanges':0}))
