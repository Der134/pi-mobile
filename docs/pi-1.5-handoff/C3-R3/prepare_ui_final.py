import pathlib,hashlib,json,zipfile,tempfile,subprocess,difflib,shutil,time
out=pathlib.Path(__file__).parent;final=out/'final-ui'
if final.exists():raise RuntimeError('final output exists')
final.mkdir()
temp=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-R3-final-',dir=r'C:\Users\12648\AppData\Local\Temp')).resolve();repo=temp/'repo';repo.mkdir();(temp/'test-tmp').mkdir()
(final/'temp-path.txt').write_text(str(temp),encoding='utf8')
archive=out/'candidate-source.zip';meta=json.loads((out/'candidate-archive.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
if sha(archive)!=meta['sha256']:raise RuntimeError('archive mismatch')
with zipfile.ZipFile(archive) as z:
 for n in z.namelist():
  p=pathlib.PurePosixPath(n)
  if p.is_absolute() or '..' in p.parts or p.name.lower()=='auth.json':raise RuntimeError('unsafe archive')
 if z.testzip():raise RuntimeError('bad zip')
 z.extractall(repo)
for row in json.loads((out/'source-before.json').read_text()):
 p=repo/row['path']
 if not p.is_file() or sha(p)!=row['sha256']:raise RuntimeError('source mismatch '+row['path'])
test=(out/'composer_overflow_fixed_test.dart').read_text(encoding='utf8')
patch=''.join(difflib.unified_diff([],test.splitlines(keepends=True),fromfile='/dev/null',tofile='b/app/test/runtime/composer_overflow_test.dart'))
testpatch=final/'composer-overflow-test.patch';testpatch.write_text(patch,encoding='utf8',newline='\n')
def run(name,argv):
 start=time.time();p=subprocess.run(list(map(str,argv)),cwd=repo,capture_output=True)
 (final/(name+'.stdout')).write_bytes(p.stdout);(final/(name+'.stderr')).write_bytes(p.stderr)
 row={'name':name,'argv':list(map(str,argv)),'cwd':str(repo),'exit':p.returncode,'seconds':round(time.time()-start,3)}
 with (final/'prepare-commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode:raise RuntimeError(name)
for name,p in [('ui-product',out/'composer-overflow-refined.patch'),('ui-test',testpatch)]:
 run(name+'-check',['git','apply','--check',p])
 run(name+'-apply',['git','apply',p])
if (repo/'app/test/runtime/composer_overflow_test.dart').read_text(encoding='utf8')!=test:raise RuntimeError('test patch mismatch')
shutil.copyfile(out/'composer-overflow-refined.patch',final/'composer-overflow-product.patch')
for n in ('C1-R2-chat-reducer.patch','C1-R2-tests.patch'):
 shutil.copyfile(out/'patches'/n,final/n)
s=(out/'run_final_checks.py').read_text(encoding='utf8')
s=s.replace("out=pathlib.Path(__file__).parent;hand=out.parent","out=pathlib.Path(__file__).parent;hand=out.parent.parent")
s=s.replace("DART_SUPPRESS_ANALYTICS='true')","DART_SUPPRESS_ANALYTICS='true',C1_R2_SUPPORT=str(temp/'settings-host-support'),C1_R2_EVIDENCE=str(out/'settings-host-evidence'))")
s=s.replace("'test/host/settings_manager_host.dart','--reporter'","'test/host/settings_manager_host.dart','test/runtime/composer_overflow_test.dart','--reporter'")
(final/'run_final_checks.py').write_text(s,encoding='utf8')
b=(out/'build_final_apk.py').read_text(encoding='utf8')
b=b.replace("'pipocket-C3-R3-debug.apk'","'pipocket-C3-R3-final-debug.apk'")
b=b.replace("'startup_experimental_patch_included':False","'startup_experimental_patch_included':False,'composer_overflow_patch_included':True")
(final/'build_final_apk.py').write_text(b,encoding='utf8')
print('new final candidate prepared',str(repo),flush=True)
