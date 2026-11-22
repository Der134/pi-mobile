from pathlib import Path
import hashlib,json,shutil,tarfile,zipfile

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'work-root.json').read_text(encoding='utf8'))['root'])
sha=lambda b:hashlib.sha256(b).hexdigest()
records=[]
allowed={'.json','.mjs','.md','.patch','.stdout','.stderr','.log'}
for agent in ['content','vocabulary','crossdraft']:
    dest=out/'evidence'/agent
    dest.mkdir(parents=True,exist_ok=True)
    for p in sorted((work/agent).iterdir()):
        if p.is_file() and p.suffix in allowed:
            shutil.copyfile(p,dest/p.name)
            records.append({'path':(dest/p.name).relative_to(out).as_posix(),'sha256':sha(p.read_bytes())})
    if agent=='content':
        history=work/agent/'review-history-before-final-2019fix'
        if history.exists():shutil.copytree(history,dest/history.name,dirs_exist_ok=True)
    if agent=='vocabulary':
        fixtures=work/agent/'test/fixtures/json-schema-test-suite/remotes/draft2020-12'
        for name in ['format-assertion-true.json','format-assertion-false.json','metaschema-no-validation.json']:
            p=dest/'test/fixtures/json-schema-test-suite/remotes/draft2020-12'/name
            p.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(fixtures/name,p)
for p in sorted(work.glob('crossdraft*.mjs'))+sorted(work.glob('crossdraft*.json')):
    dest=out/'evidence/crossdraft'/p.name
    shutil.copyfile(p,dest)
    records.append({'path':dest.relative_to(out).as_posix(),'sha256':sha(p.read_bytes())})
pkg=work/'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema'
fixture_count=0
with tarfile.open(project/'docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz') as archive:
    for member in archive:
        name=member.name.split('/',1)[-1]
        if member.isfile() and name.startswith('packages/schema/test/fixtures/'):
            assert archive.extractfile(member).read()==(pkg/Path(name).relative_to('packages/schema')).read_bytes(),name
            fixture_count+=1
assert fixture_count>0
provenance=json.loads((out/'provenance.json').read_text(encoding='utf8'))
with zipfile.ZipFile(out/'schema-dist.zip') as archive:
    assert archive.testzip() is None
    assert {n:sha(archive.read(n)) for n in archive.namelist()}==provenance['builtDist']
changes=json.loads((out/'source-changes.json').read_text(encoding='utf8'))
with zipfile.ZipFile(out/'source-overlay.zip') as archive:
    assert archive.testzip() is None
    assert {n:sha(archive.read(n)) for n in archive.namelist()}=={c['path']:c['after'] for c in changes}
result={'evidenceTopFiles':records,'fixturesUnchanged':fixture_count,'sourceOverlayFilesMatched':len(changes),'distFilesMatched':len(provenance['builtDist']),'rootLockSha256':sha((pkg.parents[1]/'package-lock.json').read_bytes()),'nodePackage':json.loads((pkg.parents[1]/'node_modules/typescript/package.json').read_text())['version']}
(out/'archive-evidence.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in result.items() if k!='evidenceTopFiles'}))
