import hashlib,json,pathlib
root=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(n):return json.loads((root/n).read_text(encoding='utf8'))
known=load('KNOWN-DIFFERENCES.json');scan=load('SCAN.json');six=load('SIX-INPUT-CHECK.json')
assert len(known['results'])==9 and all(x['expectedByOfficialSuite']!=x['actual'] for x in known['results'])
assert known['categories']=={'per-reference draft switching':2,'custom metaschema vocabulary/format policy':3,'optional content assertions':4}
assert len(six['checks'])==904 and all(x['match'] for x in six['checks'])
assert len(scan['appFiles'])==72
assert sha(root/'sources/official/packages/schema/README.md')==known['source']['readmeSha256']
assert sha(root/'sources/official/packages/schema/test/conformance.test.ts')==known['source']['testSha256']
assert scan['archives'][0]['sha256']=='1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3'
assert scan['archives'][1]['sha256']=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
v={'classification':'FACT','knownTrueMismatches':9,'newRuntimeChecks':0,'sixTextFilesMatched':904,'appLibFilesInventoried':72,'sourceReadmeAndConformanceHashesMatch':True,'tempRootsCreated':0}
(root/'VERIFY.json').write_text(json.dumps(v,indent=2)+'\n',encoding='utf8')
rows=[{'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(root.rglob('*')) if p.is_file() and p.name!='SHA256.json']
(root/'SHA256.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
for row in rows:
 p=root/row['path'];assert sha(p)==row['sha256'] and p.stat().st_size==row['bytes']
print(json.dumps({**v,'outputFilesVerified':len(rows),'outputBytes':sum(x['bytes'] for x in rows)}))
