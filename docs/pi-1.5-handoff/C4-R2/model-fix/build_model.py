from pathlib import Path,PurePosixPath
import hashlib,json,os,shutil,subprocess,time,zipfile

OUT=Path(__file__).resolve().parent
BASE=OUT.parents[1]
meta=json.loads((OUT/'OWNERSHIP.json').read_text(encoding='utf8'))
owned=Path(meta['ownedRoot']);repo=Path(meta['repo']);app=Path(meta['app']);mirror=owned/'build-mirror/app';android=mirror/'android'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for check in ['after','analyze']:
    record=json.loads((OUT/(check+'-command.json')).read_text(encoding='utf8'))
    assert record['exit']==0 and record['chatSha256']==sha(app/'lib/chat_page.dart')
assert 'No issues found' in (OUT/'analyze.stdout').read_text(encoding='utf8',errors='replace')
archive_path=OUT.parent/'consumer-fix/candidate-source.zip'
original=zipfile.ZipFile(archive_path)
changes=[]
for member in original.infolist():
    if member.is_dir():continue
    actual=(repo/Path(*PurePosixPath(member.filename).parts)).read_bytes()
    if actual!=original.read(member):changes.append(member.filename)
assert changes==['app/lib/chat_page.dart'],changes
with zipfile.ZipFile(OUT/'candidate-source.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for member in original.infolist():
        if not member.is_dir():archive.writestr(member.filename,(repo/Path(*PurePosixPath(member.filename).parts)).read_bytes())
    archive.write(app/'test/runtime/model_picker_lifecycle_test.dart','app/test/runtime/model_picker_lifecycle_test.dart')
assert zipfile.ZipFile(OUT/'candidate-source.zip').testzip() is None
patch_root=owned/'patch-check';target=patch_root/'app/lib/chat_page.dart';target.parent.mkdir(parents=True);target.write_bytes((OUT/'chat_page.before.dart').read_bytes())
patch_records=[]
for extra in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*extra,str((OUT/'model-picker-lifecycle.patch').resolve())]
    p=subprocess.run(argv,cwd=patch_root,capture_output=True,text=True,encoding='utf8')
    patch_records.append({'argv':argv,'cwd':str(patch_root),'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr});assert p.returncode==0
assert target.read_bytes()==(app/'lib/chat_page.dart').read_bytes()
(OUT/'patch-verification.json').write_text(json.dumps({'commands':patch_records,'appliedSha256':sha(target),'matchesFinalBytes':True},indent=2)+'\n',encoding='utf8')
for p in [Path('C:/Program Files/Java/jdk-22/bin/java.exe'),Path('F:/Gradle'),Path('D:/Android/sdk')]:assert p.exists(),p
for name in ['build-tmp','isolated-localappdata']:(owned/name).mkdir(exist_ok=True)
env=dict(os.environ,JAVA_HOME='C:/Program Files/Java/jdk-22',ANDROID_HOME='D:/Android/sdk',ANDROID_SDK_ROOT='D:/Android/sdk',GRADLE_USER_HOME='F:/Gradle',
         TEMP=str(owned/'build-tmp'),TMP=str(owned/'build-tmp'),TMPDIR=str(owned/'build-tmp'),LOCALAPPDATA=str(owned/'isolated-localappdata'),
         DART_SUPPRESS_ANALYTICS='true',FLUTTER_SUPPRESS_ANALYTICS='true',PUB_CACHE='C:/Users/12648/AppData/Local/Pub/Cache')
assert not mirror.exists();mirror.mkdir(parents=True)
commands=[]
def run(name,argv,cwd,accepted=(0,)):
    print('START '+name,flush=True);start=time.monotonic()
    with (OUT/(name+'.stdout')).open('wb') as stdout,(OUT/(name+'.stderr')).open('wb') as stderr:
        p=subprocess.run(list(map(str,argv)),cwd=cwd,env=env,stdout=stdout,stderr=stderr)
    commands.append({'name':name,'argv':list(map(str,argv)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.monotonic()-start,3)})
    (OUT/'build-commands.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf8')
    print('END '+name+' '+str(p.returncode),flush=True)
    if accepted is not None:assert p.returncode in accepted,name
    return p.returncode
run('mirror-copy',['robocopy',app,mirror,'/E','/XD','build','.dart_tool','.gradle','.gradle-kotlin','/XF','key.properties','local.properties','/R:1','/W:1','/NFL','/NDL','/NJH','/NJS','/NP'],owned,tuple(range(8)))
mapped=[]
for member in original.infolist():
    if member.is_dir() or not member.filename.startswith('app/'):continue
    rel=PurePosixPath(member.filename).relative_to('app')
    if rel.name in ['key.properties','local.properties']:continue
    mapped.append({'path':str(rel),'match':sha(mirror/Path(*rel.parts))==sha(app/Path(*rel.parts))})
assert all(r['match'] for r in mapped)
(OUT/'mirror-comparison.json').write_text(json.dumps(mapped,indent=2)+'\n',encoding='utf8')
shared=Path('F:/workspace/pi-mobile/pipocket/app/android')
for rel in ['gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar']:
    dst=android/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(shared/rel,dst);assert sha(dst)==sha(shared/rel)
(android/'key.properties').write_text('keyAlias=debug-placeholder\nkeyPassword=debug-placeholder\nstoreFile=debug-placeholder.keystore\nstorePassword=debug-placeholder\n',encoding='ascii')
lock=mirror/'pubspec.lock';lock_before=lock.read_bytes()
run('build-pub-get',['F:/flutter-sdk/bin/flutter.bat','--no-version-check','pub','get','--offline','--enforce-lockfile'],mirror)
assert lock.read_bytes().replace(b'\r\n',b'\n')==lock_before.replace(b'\r\n',b'\n');lock.write_bytes(lock_before)
apk=mirror/'build/app/outputs/flutter-apk/app-debug.apk';assert not apk.exists()
build_argv=['F:/flutter-sdk/bin/flutter.bat','--no-version-check','build','apk','--debug','--no-pub','--target-platform','android-arm64']
code=run('flutter-build',build_argv,mirror,accepted=None)
if code:
    for suffix in ['stdout','stderr']:shutil.copyfile(OUT/('flutter-build.'+suffix),OUT/('flutter-build-first.'+suffix))
    (OUT/'flutter-build-first-command.json').write_text(json.dumps(commands[-1],indent=2)+'\n',encoding='utf8')
    run('flutter-build',build_argv,mirror)
assert 'Built build' in (OUT/'flutter-build.stdout').read_text(encoding='utf8',errors='replace') and apk.is_file()
print('BUILD READY; full logic status is recorded separately',flush=True)
