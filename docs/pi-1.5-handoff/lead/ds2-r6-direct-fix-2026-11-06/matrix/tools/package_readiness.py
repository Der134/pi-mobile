from pathlib import Path
import hashlib,json,difflib,shutil,subprocess
lead=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
base=Path('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/app')
new=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app')
shadow=new.parent/'readiness-apply-check-v6'
dest=lead/'matrix/readiness/request-driven-r6'
assert not shadow.exists()
files=['lib/engine_service.dart','lib/ui/engine_page.dart','lib/ui/theme_signature.dart']
tests=['test/runtime/engine_readiness_test.dart','test/runtime/readiness_probe_engine.dart']
source=json.loads((lead/'lifecycle/SOURCE-HASHES.json').read_text(encoding='utf8'))
sha=lambda b:hashlib.sha256(b).hexdigest()
patch=''; hashes={}
for name in files+tests:
    old=(base/name).read_bytes() if name in files else b''
    after=(new/name).read_bytes()
    if name in files: assert sha(old)==source[name]
    assert old.decode('utf8').encode('utf8')==old and after.decode('utf8').encode('utf8')==after
    old_lines=old.decode('utf8').splitlines(keepends=True); after_lines=after.decode('utf8').splitlines(keepends=True)
    patch+=''.join(difflib.unified_diff(old_lines,after_lines,fromfile='a/'+name if old else '/dev/null',tofile='b/'+name))
    hashes[name]={'before':sha(old) if old else None,'after':sha(after)}
    if old:
      p=shadow/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
out=dest/'readiness-candidate-v6.patch'
assert not out.exists()
out.write_bytes(patch.encode('utf8'))
check=subprocess.run(['git','-c','core.autocrlf=false','apply','--check',str(out)],cwd=shadow,capture_output=True,text=True)
assert check.returncode==0, check.stderr
apply=subprocess.run(['git','-c','core.autocrlf=false','apply',str(out)],cwd=shadow,capture_output=True,text=True)
assert apply.returncode==0, apply.stderr
for name in files+tests:
  if (shadow/name).read_bytes()!=(new/name).read_bytes():
    print('different:',name,'actual',sha((shadow/name).read_bytes()),'expected',sha((new/name).read_bytes()))
    raise AssertionError('post-image differs')
record={'status':'isolated candidate; not accepted','patchSha256':sha(out.read_bytes()),'files':hashes,'checkExit':check.returncode,'applyExit':apply.returncode,'postImagesMatch':True}
(dest/'READINESS-PATCH-VERIFY.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record,indent=2))
