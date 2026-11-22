import difflib,hashlib,json,os,pathlib,shutil,subprocess,uuid
OUT=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration')
work=pathlib.Path(json.loads((OUT/'WORK-ROOT.json').read_text())['root'])
green=work/'source/app'; red=work/('red-source-'+uuid.uuid4().hex[:8])/'app'
R6=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(args,cwd):
    p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
    return {'args':args,'exit':p.returncode,'stdout':p.stdout}
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
red.parent.mkdir(exist_ok=True)
shutil.copytree(green,red,ignore=shutil.ignore_patterns('build','.dart_tool'))
shutil.copytree(green/'.dart_tool',red/'.dart_tool')
files=['workspace_manager.dart','session_manager.dart']
for name in files:
    shutil.copyfile(R6/f'patches/after-images/app__lib__{name}',red/'lib'/name)
test='test/runtime/owned_sessions_security_test.dart'
args=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub',test,'--reporter','expanded']
before=invoke(args,red)
if before['exit']==0 or before['stdout'].count('Expected: throws') != 3:
    raise ValueError('red test did not fail on expected assertion: '+before['stdout'])
diff=''
for name in files:
    left=(red/'lib'/name).read_bytes().decode('utf-8').splitlines(keepends=True)
    right=(green/'lib'/name).read_bytes().decode('utf-8').splitlines(keepends=True)
    diff+=''.join(difflib.unified_diff(left,right,fromfile='a/app/lib/'+name,tofile='b/app/lib/'+name))
patch=OUT/'owned-sessions-fix.patch'; patch.write_bytes(diff.encode('utf-8'))
check=invoke(['git','-c','core.autocrlf=false','apply','--check',str(patch)],red.parent)
if check['exit']!=0: raise ValueError('apply check failed: '+check['stdout'])
apply=invoke(['git','-c','core.autocrlf=false','apply',str(patch)],red.parent)
if apply['exit']!=0: raise ValueError('apply failed: '+apply['stdout'])
for name in files:
    if sha(red/'lib'/name)!=sha(green/'lib'/name): raise ValueError('postimage mismatch '+name)
after=invoke(args,red)
if after['exit']!=0: raise ValueError('green test failed: '+after['stdout'])
test_text=(green/test).read_bytes().decode('utf-8').splitlines(keepends=True)
test_patch=OUT/'owned-sessions-test.patch'
test_patch.write_bytes(''.join(difflib.unified_diff([],test_text,fromfile='/dev/null',tofile='b/app/'+test)).encode('utf-8'))
shutil.copyfile(green/test,OUT/'owned_sessions_security_test.dart')
data={'red':before,'green':after,'applyCheck':check,'apply':apply,'productPatchSha256':sha(patch),'testPatchSha256':sha(test_patch),'testSha256':sha(OUT/'owned_sessions_security_test.dart'),'postImages':{n:sha(green/'lib'/n) for n in files},'dependencyConfig':'copied from a leader build with matching pubspec.lock and pubspec.yaml; see ANALYZE.json'}
(OUT/'RED-GREEN.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'redExit':before['exit'],'greenExit':after['exit'],'postImages':data['postImages'],'productPatchSha256':data['productPatchSha256']}))
