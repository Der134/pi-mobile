from pathlib import Path
import difflib,hashlib,json,subprocess,tempfile
OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
DS=PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS1-R2/files'
base=Path(tempfile.mkdtemp(prefix='test-adaptation-check-',dir=WORK))
parts=[];rows=[]
for name in ['ds1_r1_contract_host.dart','ds1_r2_exception_host.dart','leader_exception_classification_test.dart']:
    rel='app/test/host/'+name
    old=(DS/rel).read_bytes() if (DS/rel).exists() else b''
    new=(WORK/'repo'/rel).read_bytes()
    target=OUT/'adapted-tests'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(new)
    source=base/rel;source.parent.mkdir(parents=True,exist_ok=True)
    if old:source.write_bytes(old)
    parts.extend(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile='a/'+rel if old else '/dev/null',tofile='b/'+rel))
    rows.append({'path':rel,'beforeSha256':hashlib.sha256(old).hexdigest() if old else None,'afterSha256':hashlib.sha256(new).hexdigest()})
patch=OUT/'tests-existing-contract-adaptation.patch';patch.write_bytes(''.join(parts).encode())
commands=[]
for flags in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*flags,str(patch)]
    p=subprocess.run(argv,cwd=base,capture_output=True);assert p.returncode==0,p.stderr
    commands.append({'argv':argv,'exit':p.returncode})
for r in rows:assert hashlib.sha256((base/r['path']).read_bytes()).hexdigest()==r['afterSha256']
(OUT/'TEST-PATCH-VERIFICATION.json').write_text(json.dumps({'files':rows,'commands':commands,'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'gateReason':'First-save explicitly prepares same lock runtime; unavailable archive must fail closed; legacy leader assertion updates only changed exception category'},indent=2),encoding='utf8')
print(json.dumps({'files':len(rows),'checkApplyAndBytes':True}))
