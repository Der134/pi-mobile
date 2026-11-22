from pathlib import Path,PurePosixPath
import hashlib,json,os,shutil,stat,subprocess,tempfile,zipfile
OUT=Path(__file__).resolve().parent
ARCHIVE=OUT.parent/'consumer-fix/candidate-source.zip'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ARCHIVE)=='676459fa773b416da2452e637322be8d1c0ff03cf5f6164e0c3c10e9fc6c74e9'
owned=Path(tempfile.mkdtemp(prefix='pipocket-C4-R2-model-fix-')).resolve()
repo=owned/'repo';repo.mkdir()
with zipfile.ZipFile(ARCHIVE) as archive:
 for item in archive.infolist():
  path=PurePosixPath(item.filename)
  assert not path.is_absolute() and '..' not in path.parts and '\\' not in item.filename and path.name.lower()!='auth.json'
  assert not stat.S_ISLNK(item.external_attr>>16)
  target=repo/Path(*path.parts)
  if item.is_dir():target.mkdir(parents=True,exist_ok=True);continue
  target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(archive.read(item))
app=repo/'app'
shutil.copyfile(OUT/'model_picker_lifecycle_test.dart',app/'test/runtime/model_picker_lifecycle_test.dart')
shutil.copyfile(OUT/'fixture-engine.js',owned/'fixture-engine.js')
shutil.copyfile(app/'lib/chat_page.dart',OUT/'chat_page.before.dart')
meta={'classification':'FACT','ownedRoot':str(owned),'repo':str(repo),'app':str(app),'sourceArchiveSha256':sha(ARCHIVE),
 'baselineChatSha256':sha(app/'lib/chat_page.dart'),'baselineProviderSha256':sha(app/'lib/ui/providers_page.dart'),'deniedTempAccessed':False,'deviceActions':0}
(OUT/'OWNERSHIP.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
env=dict(os.environ,CI='true',DART_SUPPRESS_ANALYTICS='true',FLUTTER_SUPPRESS_ANALYTICS='true',PUB_CACHE='C:/Users/12648/AppData/Local/Pub/Cache')
lock=app/'pubspec.lock';original=lock.read_bytes()
argv=['F:/flutter-sdk/bin/flutter.bat','--no-version-check','pub','get','--offline','--enforce-lockfile']
p=subprocess.run(argv,cwd=app,env=env,capture_output=True)
(OUT/'pub-get.stdout').write_bytes(p.stdout);(OUT/'pub-get.stderr').write_bytes(p.stderr)
assert lock.read_bytes().replace(b'\r\n',b'\n')==original.replace(b'\r\n',b'\n');lock.write_bytes(original)
(OUT/'prepare-command.json').write_text(json.dumps({'argv':argv,'cwd':str(app),'exit':p.returncode},indent=2)+'\n',encoding='utf8')
assert p.returncode==0
print(json.dumps(meta))
