from pathlib import Path,PurePosixPath
import hashlib,json,shutil,tarfile,tempfile,zipfile

out=Path(__file__).resolve().parent
project=out.parents[4]
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
archive=project/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
source_manifest=project/'docs/pi-1.5-handoff/C3-R4/final-v2-checks/source-before.json'
expected_archive='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
expected_manifest='d02b37e07976f0574b93eca1364778823a5a708aa00993c0503fe3587fd8c5e5'
assert sha(archive)==expected_archive,'C3 frozen source archive changed'
assert sha(source_manifest)==expected_manifest,'C3 source manifest changed'
rows=json.loads(source_manifest.read_text(encoding='utf8'))
expected={r['path']:r for r in rows}
assert len(rows)==len(expected)==600
work=Path(tempfile.mkdtemp(prefix='pipocket-unified-direct-'))
repo=work/'repo'
repo.mkdir()
(out/'work-root.json').write_text(json.dumps({'root':str(work),'repo':str(repo),'baselineArchive':str(archive),'baselineArchiveSha256':expected_archive,'buildAuthorizedYet':False,'soleWriter':'lens_matrix'},indent=2),encoding='utf8')
checks=[]
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 files=[i for i in z.infolist() if not i.is_dir()]
 assert len(files)==600 and {i.filename for i in files}==set(expected)
 for item in files:
  name=PurePosixPath(item.filename)
  assert not name.is_absolute() and '..' not in name.parts
  assert name.name.lower()!='auth.json' and '.git' not in name.parts
  assert (item.external_attr>>16)&0o170000 != 0o120000,'symlink refused'
  raw=z.read(item)
  assert len(raw)==expected[item.filename]['bytes'] and hashlib.sha256(raw).hexdigest()==expected[item.filename]['sha256'],item.filename
  dest=repo.joinpath(*name.parts);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
  assert sha(dest)==expected[item.filename]['sha256']
  checks.append({'path':item.filename,'sha256':sha(dest),'bytes':dest.stat().st_size})
(out/'source-00-baseline.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
(out/'BASELINE-VERIFICATION.json').write_text(json.dumps({'archiveSha256':expected_archive,'manifestSha256':expected_manifest,'zipTest':True,'archiveMembersMatched':len(checks),'extractedMembersMatched':len(checks),'repo':str(repo),'conflicts':[]},indent=2),encoding='utf8')
assets=repo/'app/assets/engine'
assert sha(assets/'pi.tgz')=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
assert json.loads((assets/'engine_manifest.json').read_text())=={'assetVersion':13,'piVersion':'1.5.0'}
schema=project/'docs/pi-1.5-handoff/lead/schema-nine-fix'
manifest=json.loads((schema/'SHA256.json').read_text())
input_expected={r['path']:r for r in manifest}
asset_records=[]
for name in ['pi.tgz','engine_manifest.json']:
 src=schema/'candidate/app/assets/engine'/name
 expected_row=input_expected['candidate/app/assets/engine/'+name]
 assert sha(src)==expected_row['sha256'] and src.stat().st_size==expected_row['bytes']
 if name=='pi.tgz':assert sha(src)=='b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801'
 else:assert sha(src)=='c5a2f0dc343cdbc5b7dd5b1e089ddcd25b071c83f3c9d6001d3a294fd79d4200'
 asset_records.append({'source':str(src),'target':'app/assets/engine/'+name,'beforeSha256':sha(assets/name),'afterSha256':sha(src),'bytes':src.stat().st_size})
verified=json.loads((schema/'asset-verification.json').read_text())
member_rows=[]
with tarfile.open(schema/'candidate/app/assets/engine/pi.tgz') as t:
 files=[m for m in t if m.isfile()]
 assert len(files)==6421 and {m.name for m in files}==set(verified['files'])
 for m in files:
  value=hashlib.sha256(t.extractfile(m).read()).hexdigest()
  assert value==verified['files'][m.name],m.name
  member_rows.append({'path':m.name,'sha256':value})
(out/'asset14-member-verification.json').write_text(json.dumps(member_rows,indent=2),encoding='utf8')
for record in asset_records:
 shutil.copyfile(record['source'],repo/record['target'])
 assert sha(repo/record['target'])==record['afterSha256']
assert json.loads((assets/'engine_manifest.json').read_text())=={'assetVersion':14,'piVersion':'1.5.0'}
after=[{'path':r['path'],'bytes':(repo/r['path']).stat().st_size,'sha256':sha(repo/r['path'])} for r in rows]
changed=[r['path'] for r in after if r['sha256']!=expected[r['path']]['sha256']]
assert sorted(changed)==['app/assets/engine/engine_manifest.json','app/assets/engine/pi.tgz']
(out/'source-01-schema14.json').write_text(json.dumps(after,indent=2),encoding='utf8')
(out/'ASSET14-VERIFICATION.json').write_text(json.dumps({'assetVersion':14,'piVersion':'1.5.0','verifiedMembers':6421,'assetVerificationInputSha256':sha(schema/'asset-verification.json'),'records':asset_records,'changedPaths':changed,'conflicts':[]},indent=2),encoding='utf8')
(out/'STEPS.json').write_text(json.dumps({'steps':[{'step':0,'action':'verify frozen archive, manifest and extract','result':'600/600 exact','conflicts':[]},{'step':1,'action':'verify real schema14 pair, all6421 members then install pair','result':'asset14/1.5.0 exact; only2 paths changed','conflicts':[]}],'next':'Await exact reviewed integration/C4 patches; no APK build yet'},indent=2),encoding='utf8')
print(json.dumps({'repo':str(repo),'baselineExact':len(checks),'schemaMembersExact':len(member_rows),'assetVersion':14,'conflicts':[]}))
