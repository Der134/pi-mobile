from pathlib import Path,PurePosixPath
import hashlib,json,os,shutil,subprocess,time,zipfile

OUT=Path(__file__).resolve().parent
BASE=OUT.parents[1]
meta=json.loads((OUT/'OWNERSHIP.json').read_text(encoding='utf8'))
owned=Path(meta['ownedRoot']);repo=Path(meta['repo']);app=Path(meta['app']);mirror=owned/'build-mirror/app';android=mirror/'android'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for check in ['after','analyze']:
    record=json.loads((OUT/(check+'-command.json')).read_text(encoding='utf8'))
    assert record['exit']==0 and record['providerSha256']==sha(app/'lib/ui/providers_page.dart')
assert 'No issues found' in (OUT/'analyze.stdout').read_text(encoding='utf8',errors='replace')
archive_path=BASE/'C3-R4/final-v2/candidate-source.zip'
original=zipfile.ZipFile(archive_path)
changes=[]
for member in original.infolist():
    if member.is_dir():continue
    actual=(repo/Path(*PurePosixPath(member.filename).parts)).read_bytes()
    if actual!=original.read(member):changes.append(member.filename)
assert changes==['app/lib/ui/providers_page.dart'],changes
with zipfile.ZipFile(OUT/'candidate-source.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for member in original.infolist():
        if not member.is_dir():archive.writestr(member.filename,(repo/Path(*PurePosixPath(member.filename).parts)).read_bytes())
    archive.write(app/'test/runtime/provider_form_lifecycle_test.dart','app/test/runtime/provider_form_lifecycle_test.dart')
assert zipfile.ZipFile(OUT/'candidate-source.zip').testzip() is None
patch_root=owned/'patch-check';target=patch_root/'app/lib/ui/providers_page.dart';target.parent.mkdir(parents=True);target.write_bytes((OUT/'providers_page.before.dart').read_bytes())
patch_records=[]
for extra in [['--check'],[]]:
    argv=['git','-c','core.autocrlf=false','apply',*extra,str((OUT/'provider-form-lifecycle.patch').resolve())]
    p=subprocess.run(argv,cwd=patch_root,capture_output=True,text=True,encoding='utf8')
    patch_records.append({'argv':argv,'cwd':str(patch_root),'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr});assert p.returncode==0
assert target.read_bytes()==(app/'lib/ui/providers_page.dart').read_bytes()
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
logic=json.loads((OUT/'logic-command.json').read_text(encoding='utf8'))
assert logic['exit']==0 and logic['providerSha256']==sha(app/'lib/ui/providers_page.dart')
assert '63/63' in (OUT/'logic.stdout').read_text(encoding='utf8',errors='replace')
hash_before=sha(apk);assert hash_before!='c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6'
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
    pi_sha=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
assert manifest=={'assetVersion':13,'piVersion':'1.5.0'} and pi_sha=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
dst=OUT/'pipocket-C4-R2-provider-debug.apk';assert not dst.exists();shutil.copyfile(apk,dst)
hashes=[sha(apk),sha(dst),sha(apk),sha(dst)];assert all(h==hash_before for h in hashes)
with zipfile.ZipFile(dst) as z:assert z.testzip() is None
run('apk-badging',['D:/Android/sdk/build-tools/36.0.0/aapt.exe','dump','badging',dst],OUT)
assert "package: name='com.pipocket.pipoc.debug'" in (OUT/'apk-badging.stdout').read_text(encoding='utf8',errors='replace')
binding={'classification':'FACT','sha256':hash_before,'bytes':dst.stat().st_size,'package':'com.pipocket.pipoc.debug','sourceArchiveSha256':sha(OUT/'candidate-source.zip'),
         'providerSha256':sha(app/'lib/ui/providers_page.dart'),'mirrorApk':str(apk),'fourSourceDeliveryReads':hashes,'zipValid':True,'manifest':manifest,'piTgzSha256':pi_sha,
         'deviceInstalledHash':'UNKNOWN pending root actual device replay','originalSourceSha256':meta['sourceArchiveSha256'],'productChanges':changes,'newTest':'app/test/runtime/provider_form_lifecycle_test.dart'}
(OUT/'APK-BINDING.json').write_text(json.dumps(binding,indent=2)+'\n',encoding='utf8')
print('APK READY '+hash_before,flush=True)
