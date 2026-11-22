from pathlib import Path
import difflib,hashlib,json,subprocess,tempfile
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
base=Path(tempfile.mkdtemp(prefix='auth-patch-check-',dir=WORK))
rows=[];parts=[]
for name in ['settings_manager.dart','settings_file_lock.dart']:
    rel='app/lib/'+name
    before=(OUT/'auth-preimages'/rel).read_bytes();after=(WORK/'repo'/rel).read_bytes()
    target=OUT/'auth-files'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(after)
    check=base/rel;check.parent.mkdir(parents=True,exist_ok=True);check.write_bytes(before)
    parts.extend(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
    rows.append({'path':rel,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest()})
patch=OUT/'product-auth-common-lock.patch';patch.write_bytes(''.join(parts).encode())
commands=[]
for flags in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*flags,str(patch)]
    p=subprocess.run(argv,cwd=base,capture_output=True);assert p.returncode==0,p.stderr
    commands.append({'argv':argv,'exit':p.returncode})
for row in rows:assert hashlib.sha256((base/row['path']).read_bytes()).hexdigest()==row['afterSha256']
test=OUT/'leader_auth_lock_test.dart'
target=OUT/'auth-files/app/test/host/leader_auth_lock_test.dart';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(test.read_bytes())
testpatch=OUT/'tests-auth-common-lock.patch'
testpatch.write_text(''.join(difflib.unified_diff([],test.read_text(encoding='utf8').splitlines(True),fromfile='/dev/null',tofile='b/app/test/host/leader_auth_lock_test.dart')),encoding='utf8',newline='')
for flags in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*flags,str(testpatch)]
    p=subprocess.run(argv,cwd=base,capture_output=True);assert p.returncode==0,p.stderr
    commands.append({'argv':argv,'exit':p.returncode})
(OUT/'AUTH-PATCH-VERIFICATION.json').write_text(json.dumps({'files':rows,'commands':commands,'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'testSha256':hashlib.sha256(test.read_bytes()).hexdigest(),'appliesAfter':'product-settings-closeout-on-ds1-r2.patch','scope':'App auth save/delete + matching actual auth async stale30s; settings stale10s and wait budget5s unchanged'},indent=2),encoding='utf8')
print(json.dumps({'productFiles':2,'checkApplyAndBytes':True,'patch':str(patch)}))
