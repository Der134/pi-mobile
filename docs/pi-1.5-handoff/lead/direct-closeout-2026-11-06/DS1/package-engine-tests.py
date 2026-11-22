from pathlib import Path
import difflib,hashlib,json,subprocess,tempfile
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
parts=[];rows=[]
base=Path(tempfile.mkdtemp(prefix='engine-test-check-',dir=WORK))
for name in ['leader_engine_first_create_test.dart','leader_auth_first_create_test.dart']:
    rel='app/test/host/'+name
    content=(OUT/name).read_bytes()
    target=OUT/'engine-test-files'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
    parts.extend(difflib.unified_diff([],content.decode().splitlines(True),fromfile='/dev/null',tofile='b/'+rel))
    rows.append({'path':rel,'afterSha256':hashlib.sha256(content).hexdigest()})
patch=OUT/'tests-engine-first-create.patch';patch.write_bytes(''.join(parts).encode())
commands=[]
for flags in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*flags,str(patch)]
    p=subprocess.run(argv,cwd=base,capture_output=True);assert p.returncode==0,p.stderr
    commands.append({'argv':argv,'exit':p.returncode})
for row in rows:assert hashlib.sha256((base/row['path']).read_bytes()).hexdigest()==row['afterSha256']
(OUT/'ENGINE-TEST-PATCH.json').write_text(json.dumps({'files':rows,'commands':commands,'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'scope':'Unbundled engine module mutex tests, root bundle/CLI validation still required'},indent=2),encoding='utf8')
print(json.dumps({'testFiles':2,'checkApplyAndBytes':True}))
