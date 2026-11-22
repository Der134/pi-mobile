from pathlib import Path
import hashlib,json,zipfile,zlib

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
C3=ROOT/'C3-R4'
def sha_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
audit=json.loads((C3/'final-artifact-audit.json').read_text(encoding='utf8'))
by={x['name']:x for x in audit['items']}
result={'artifacts':[],'existingMirrorAndPulledFiles':[],'scope':'read-only fixed artifacts; no device commands, unsafe legacy diagnostics or auth files read'}
for name in ['source','main','diagnostic-safe']:
    row=by[name];p=Path(row['path'])
    first=sha_file(p);second=sha_file(p)
    assert first==second==row['sha256']==row['second_sha256'],name
    with zipfile.ZipFile(p) as archive:
        entries=archive.infolist()
        private=[x.filename for x in entries if Path(x.filename).name.lower()=='auth.json']
        assert not private,'auth file present: do not inspect'
        bad=archive.testzip()
        assert bad is None,name
        item={'name':name,'bytes':p.stat().st_size,'sha256':first,'secondReadMatch':True,'zipBadEntry':bad,'entries':len(entries),'authFiles':len(private)}
        if name=='source':
            service=archive.read('app/lib/engine_service.dart')
            log=archive.read('app/lib/engine_log.dart')
            item.update(engineServiceSha256=sha(service),engineLogSha256=sha(log),lockSha256=sha(archive.read('app/pubspec.lock')))
        else:
            member='assets/flutter_assets/assets/engine/pi.tgz'
            manifest='assets/flutter_assets/assets/engine/engine_manifest.json'
            binding=json.loads((C3/('final-v2' if name=='main' else 'trace-life-safe')/'apk-binding.json').read_text(encoding='utf8'))
            assert sha(archive.read(member))==binding['asset_sha256']
            assert json.loads(archive.read(manifest))==binding['asset_manifest']
            item.update(assetSha256=binding['asset_sha256'],assetManifest=binding['asset_manifest'])
    result['artifacts'].append(item)
allowed=['final-v2 mirror','trace-life-safe mirror','final-v2/phone-matrix pulled base','final-v2/phone-recovery-and-cases pulled base','final-v2/phone-interrupt pulled base','final-v2/tablet-recovery-and-cases pulled base','trace-life-safe/phone-diagnostic-safe pulled base']
for name in allowed:
    row=by[name];p=Path(row['path'])
    if not p.is_file():
        result['existingMirrorAndPulledFiles'].append({'name':name,'exists':False,'classification':'UNKNOWN','missingEvidence':'original pulled/mirror file not present for this independent read'})
        continue
    actual=sha_file(p);assert actual==row['expected'],name
    item={'name':name,'exists':True,'sha256':actual,'matchesExpected':True}
    if name.endswith('mirror'):
        app=p.parents[4]
        service=app/'lib/engine_service.dart'
        item.update(engineServiceSha256=sha_file(service),lockSha256=sha_file(app/'pubspec.lock'))
    result['existingMirrorAndPulledFiles'].append(item)
frozen=json.loads((C3/'trace-life-safe/frozen.json').read_text(encoding='utf8'))
assert sha_file(C3/'trace-life-safe/trace-safe.patch')==frozen['trace_patch_sha256']
assert result['artifacts'][0]['sha256']==frozen['base_source_sha256']
assert result['artifacts'][0]['engineServiceSha256']=='2a6bb92d408d1debe894705a12fe651643655287fdd7b17c703ffb3710dd2317'
safe_mirror=next(x for x in result['existingMirrorAndPulledFiles'] if x['name']=='trace-life-safe mirror')
if safe_mirror['exists']:assert safe_mirror['engineServiceSha256']==frozen['engine_sha256']
result['safePatchSha256']=frozen['trace_patch_sha256']
result['safeEngineSha256']=frozen['engine_sha256']
HERE.mkdir(parents=True,exist_ok=True)
(HERE/'ARTIFACT-CHECK.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps({'artifacts':len(result['artifacts']),'shaAndCrcMatch':True,'mirrorPulledRechecks':sum(x['exists'] for x in result['existingMirrorAndPulledFiles']),'safePatchMatch':True}))
