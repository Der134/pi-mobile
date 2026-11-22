from pathlib import Path
import hashlib,json,shutil
out=Path(__file__).parent
w=json.loads((out/'WORKSPACE.json').read_text());controller=Path(w['root']);base=Path(w['base'])
src=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-after-lead16-R3b')
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
final=json.loads((base/'checks/FINAL-CHECKS.json').read_text(encoding='utf8'))
if not final['allPassed'] or final['delivery']['seal']['mode']!='sealed':raise ValueError('Replay not sealed/pass')
if final['newR3Counts']['cliTotal']!=78 or final['newR3Counts']['metadataChecks']!=46:raise ValueError('Unexpected scope')
post=json.loads((src/'checks/post-image-r3.json').read_text(encoding='utf8'))
approved=out/'accepted-scripts';approved.mkdir()
for rel,value in post['files'].items():
    p=base/'work'/rel
    if sha(p)!=value:raise ValueError('Replayed script changed: '+rel)
    target=approved/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
fixture=out/'accepted-fixtures';fixture.mkdir()
shutil.copyfile(src/'fixtures/faux-server-r2.mjs',fixture/'faux-server-r2.mjs')
archive=out/'independent-replay';archive.mkdir()
shutil.copytree(base/'checks',archive/'checks')
shutil.copyfile(base/'OPERATIONS.jsonl',archive/'OPERATIONS.jsonl')
if (controller/'fix/evidence').exists():shutil.copytree(controller/'fix/evidence',out/'fixed-metadata-evidence')
checks=[]
for p in (base/'checks').rglob('*'):
    if p.is_file():
        rel=p.relative_to(base).as_posix();value=sha(p)
        if sha(archive/rel)!=value:raise ValueError('Evidence copy mismatch')
        checks.append({'path':'independent-replay/'+rel,'sha256':value})
(out/'ARCHIVE-CHECKS.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf8')
def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()
tests={p.relative_to(src/'tests').as_posix():sha(p) for p in (src/'tests').rglob('*') if p.is_file() and '__pycache__' not in p.parts}
patches={p.relative_to(src/'patches').as_posix():sha(p) for p in (src/'patches').rglob('*') if p.is_file()}
combined=dict(patches)
workers=src.parent
for directory,names in [('DS3-after-lead16-R2',['DS3-R2-baseline-narrow.patch','DS3-R2-lifecycle-additions.patch']),('DS3-after-lead16-R1b',['DS3-R1-baseline-narrow.patch','DS3-R1-lifecycle-additions.patch'])]:
    for name in names:combined[name]=sha(workers/directory/'patches'/name)
correction=json.loads((out/'CORRECTION.json').read_text())
overlay=dict(tests);overlay['faux-metadata-check.mjs']=correction['candidateSha256']
identity={'authorManifestSha256':sha(src/'SHA256.json'),'toolPatchSha256':sha(src/'patches/DS3-R3-request-contract.patch'),
 'scriptTreeSha256':post['treeSha256'],'scriptFiles':post['files'],'scriptCount':len(post['files']),
 'authorTestsTreeSha256':digest(tests),'authorThreePatchTreeSha256':digest(patches),'replaySevenPatchTreeSha256':digest(combined),
 'leaderOverlayTestsTreeSha256':digest(overlay),'leaderTestCorrection':correction,
 'fixtureSha256':sha(fixture/'faux-server-r2.mjs'),
 'scope':'Accepted host tooling and controlled request contract, scripts ready as DS6 test input after final APK gate; no device pass'}
if identity['authorTestsTreeSha256']!=final['delivery']['testsTreeSha256'] or identity['replaySevenPatchTreeSha256']!=final['delivery']['patchesTreeSha256']:
    raise ValueError('Live replay bytes differ from delivered trees')
(out/'SCRIPT-IDENTITIES.json').write_text(json.dumps(identity,indent=2)+'\n',encoding='utf8')
print(json.dumps({'scriptCount':identity['scriptCount'],'scriptTree':identity['scriptTreeSha256'],'archiveFilesVerified':len(checks),'overlayTestsTree':identity['leaderOverlayTestsTreeSha256']}))
