from pathlib import Path
import datetime,hashlib,json,zipfile
out=Path(__file__).resolve().parent
project=out.parents[4]
root=json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root']
cleanup={'classification':'FACT','at':datetime.datetime.now().astimezone().isoformat(),'path':root,'action':'native inline PowerShell Remove-Item after exact owned TEMP validation','result':'CreateProcess rejected: blocked by policy','processCreated':False,'deletionExecuted':False,'existsAfterRejectedCall':Path(root).exists(),'retryOrAlternateDeletion':False,'oldRetainedRootsTouched':False}
(out/'CLEANUP.json').write_text(json.dumps(cleanup,indent=2),encoding='utf8')
meta=json.loads((out/'PATCH-VERIFICATION.json').read_text(encoding='utf8'))
(out/'CHANGED_FILES.json').write_text(json.dumps({'classification':'FACT','base':'DS2-R2 sealed scripts','productChanges':[],'postImages':meta['postImages'],'patchSha256':meta['patchSha256'],'sharedAppModified':False,'originalWorkerDeliveryModified':False},ensure_ascii=False,indent=2),encoding='utf8')
(out/'OPEN-ITEMS.json').write_text(json.dumps({'classification':'UNKNOWN','owner':'parent /root for final combination and devices','items':[{'id':'DEVICE','missing':'same frozen APK real phone/tablet 13 tools, native links, permission, UI and resource evidence'},{'id':'CURRENT-SESSION','missing':'dedicated new session plus parent debug read-only active session identity; tool semantic labels do not carry toolCallId'},{'id':'PUBLIC-RESET-FINAL','missing':'parent final-combination public reset/pihome canary and recovery APK checks; no new quarantine policy needed'},{'id':'CLEANUP','missing':'current owned TEMP retained after policy rejection; no retry in this task'}]},ensure_ascii=False,indent=2),encoding='utf8')
source=project/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
h=hashlib.sha256()
with source.open('rb') as f:
    for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
assert h.hexdigest()=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
with zipfile.ZipFile(source) as z:ui=z.read('app/lib/ui/chat.dart')
assert b"final semanticLabel = '" in ui and '工具 $toolLabel，$stateLabel'.encode() in ui and '执行成功'.encode() in ui
(out/'UI-SHAPE-SOURCE.json').write_text(json.dumps({'source':str(source),'sourceSha256':h.hexdigest(),'member':'app/lib/ui/chat.dart','memberSha256':hashlib.sha256(ui).hexdigest(),'contract':'PiToolCard semantic label: 工具 <toolLabel>，<stateLabel>; successful terminal stateLabel=执行成功','usedIn':'ds6_app_runner.ui_card_checks + test-only app_e2e.dump_xml positive shape'},ensure_ascii=False,indent=2),encoding='utf8')
for record in json.loads((out/'TRANSPORT-TRACES.json').read_text(encoding='utf8'))['traces']:
    assert hashlib.sha256((out/record['path']).read_bytes()).hexdigest()==record['sha256']
manifest=out/'SHA256.json'
members=[]
for p in sorted((p for p in out.rglob('*') if p.is_file() and p!=manifest),key=lambda p:p.relative_to(out).as_posix()):
    members.append({'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest.write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'selfIncluded':False,'files':members},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for repeat in range(2):
    actual={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file() and p!=manifest}
    assert actual=={r['path'] for r in members}
    for r in members:
        p=out/r['path'];assert p.stat().st_size==r['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
print(json.dumps({'members':len(members),'doubleReadAllMatch':True,'manifestSha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'patchSha256':meta['patchSha256'],'tempRetainedAfterPolicyRejection':True}))
