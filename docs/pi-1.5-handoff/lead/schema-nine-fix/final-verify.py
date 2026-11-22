from pathlib import Path
import hashlib,json,re,subprocess,tarfile,zipfile

out=Path(__file__).resolve().parent
project=out.parents[3]
sha=lambda b:hashlib.sha256(b).hexdigest()
asset=json.loads((out/'asset-verification.json').read_text(encoding='utf8'))
archive=out/'candidate/app/assets/engine/pi.tgz'
assert sha(archive.read_bytes())==asset['sha256']==sha(archive.read_bytes())
with tarfile.open(archive) as tar:
    actual={m.name:sha(tar.extractfile(m).read()) for m in tar if m.isfile()}
assert actual==asset['files']
assert len(actual)==6421
for name in ['fixed-suite.json','runtime-suite.json']:
    result=json.loads((out/name).read_text(encoding='utf8'))
    assert result['cases']==4213 and not result['failures'] and not result['disagreements']
    assert len(result['watched'])==9 and all(r['expected']==r['actual'] for r in result['watched'])
assert re.search(r'8732 passed\s*\|\s*17 skipped', (out/'vitest.stdout').read_text(encoding='utf8'))
for name in ['source-overlay.zip','schema-dist.zip']:
    with zipfile.ZipFile(out/name) as z:assert z.testzip() is None
install=out/'asset-install'
for name,expected in json.loads((install/'SHA256.json').read_text(encoding='utf8')).items():
    data=(install/name).read_bytes();assert len(data)==expected['bytes'] and sha(data)==expected['sha256'],name
assert json.loads((install/'COMMAND.json').read_text(encoding='utf8'))['exitCode']==0
status=json.loads((out/'STATUS-UPDATE.json').read_text(encoding='utf8'))
assert status['counts']=={'FACT_LOCAL':122,'FACT_PARTIAL':10,'UNKNOWN':2}
assert status['changedRows']==['schema-001']
assert sha((project/'docs/pi-1.5-handoff/C1-R5/COVERAGE-ROWS.json').read_bytes())==status['priorTableSha256']
assert sha((project/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz').read_bytes())=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
tracked=subprocess.run(['git','-C',str(project/'pipocket'),'status','--porcelain=v1','--untracked-files=no'],capture_output=True,check=True)
assert tracked.stdout.strip()==b'',tracked.stdout
protected=(project/'pi-agent-feature-book.md').read_bytes().splitlines(keepends=True)
protected_body=sha(b''.join(protected[:2]+protected[8:]))
assert protected_body=='99124e627c41deae71bb1b1ef50e2df8c9ad2888558251faa17835582c9f98a0'
entries=[]
for p in sorted(out.rglob('*')):
    if p.is_file() and p not in [out/'SHA256.json',out/'FINAL-VERIFY.json']:
        data=p.read_bytes();entries.append({'path':p.relative_to(out).as_posix(),'bytes':len(data),'sha256':sha(data)})
(out/'SHA256.json').write_text(json.dumps(entries,indent=2),encoding='utf8')
for record in entries:
    p=out/record['path'];data=p.read_bytes();assert len(data)==record['bytes'] and sha(data)==record['sha256']
result={'classification':'FACT','files':len(entries),'allDeliveryHashesMatch':True,'assetMembers':len(actual),'assetSha256':asset['sha256'],'sourceZipCrc':True,'distZipCrc':True,'originalNineMatch':True,'suiteCases':4213,'vitestPass':8732,'vitestSkip':17,'sharedAppTrackedChanges':0,'priorW3AssetUnchanged':True,'priorC1TableUnchanged':True,'protectedBookBodySha256':protected_body,'manifestSha256':sha((out/'SHA256.json').read_bytes()),'manifestScope':'All delivery files except root SHA256.json and root FINAL-VERIFY.json.'}
(out/'FINAL-VERIFY.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps(result))
