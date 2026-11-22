import difflib, hashlib, json, os, pathlib, shutil, subprocess, sys, uuid, zipfile

out = pathlib.Path(__file__).parent
lead = out.parent
prev = lead / 'lens-v6-build'
info = json.loads((prev/'PREPARE.json').read_text(encoding='utf8'))
source = pathlib.Path(info['target'])
old_apk = prev/'pipocket-lens-v6-diagnostic-debug.apk'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(old_apk)=='0a78a8e03b67a6b221c8c0548a0d53cf09b3e14be849f6c86b61dfe3ec3814e7'
orig = json.loads((prev/'COPIES.json').read_text(encoding='utf8'))['files']
for rel,digest in orig.items():
    assert sha(source/rel)==digest,rel
for name,digest in info['v6_assets'].items(): assert sha(source/'assets/engine'/name)==digest
assert sha(source/'android/app/build.gradle.kts')==info['gradle_after']
probes = lead/'matrix/spawn-preload'
pin = {'preload.cjs':'1e5877dcb7d6f302ddeb95b260bf54ffdfa80a4fc56460404a9168479fb3723b',
       'trace-core.cjs':'0a86068e21bb2f136bc35b4b36b10bb89753763f4d5b5e6341e2c56435060911'}
for name,digest in pin.items(): assert sha(probes/name)==digest
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
root=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('spawn-diag-'+uuid.uuid4().hex)
target=root/'app'; target.mkdir(parents=True)
for folder in ('lib','assets'):
    shutil.copytree(source/folder,target/folder)
def ignore(directory,names): return {x for x in names if x in {'.gradle','build'}}
shutil.copytree(source/'android',target/'android',ignore=ignore)
for name in ('pubspec.yaml','pubspec.lock','analysis_options.yaml','.metadata'): shutil.copyfile(source/name,target/name)
for rel,digest in orig.items(): assert sha(target/rel)==digest and not os.path.samestat((source/rel).stat(),(target/rel).stat()),rel
gradle='android/app/build.gradle.kts'
assert sha(target/gradle)==info['gradle_after']
trace='probe-spawn-0a5c31e9b24d489cbf7e02a934c76d81'
assert len(trace.split('-')[-1])==32
path=target/'lib/engine_service.dart'
before=path.read_bytes(); text=before.decode('utf8')
anchor='      final heapNodeOptions = await engineHeapNodeOptions();\r\n      final spec = LaunchSpec('
if anchor not in text: anchor=anchor.replace('\r\n','\n')
assert text.count(anchor)==1
lineending='\r\n' if '\r\n' in anchor else '\n'
addition=("      final diagnosticTraceDir = '${support.path}/"+trace+"';"+lineending+
          "      final diagnosticNodeOptions = (((extra['env'] as Map?) ?? const {})['NODE_OPTIONS']?.toString() ?? heapNodeOptions ?? '');"+lineending)
text=text.replace(anchor, '      final heapNodeOptions = await engineHeapNodeOptions();'+lineending+addition+'      final spec = LaunchSpec(',1)
old_node="          'NODE_OPTIONS': ?heapNodeOptions,"+lineending+"          'TMPDIR': tempDir.path,"
assert text.count(old_node)==1
text=text.replace(old_node,"          'TMPDIR': tempDir.path,",1)
anchor2="          for (final e in ((extra['env'] as Map?) ?? const {}).entries)"+lineending+"            e.key.toString(): e.value.toString(),"+lineending+"          if (lens != null) ...{"
assert text.count(anchor2)==1
text=text.replace(anchor2,"          for (final e in ((extra['env'] as Map?) ?? const {}).entries)"+lineending+"            e.key.toString(): e.value.toString(),"+lineending+"          'NODE_OPTIONS': '$diagnosticNodeOptions --require=$diagnosticTraceDir/preload.cjs'.trim(),"+lineending+"          'PI_POCKET_TRACE_ROOT': diagnosticTraceDir,"+lineending+"          if (lens != null) ...{",1)
path.write_bytes(text.encode('utf8'))
after=path.read_bytes()
diff=''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/lib/engine_service.dart',tofile='b/lib/engine_service.dart'))
(out/'source-diff.patch').write_text(diff,encoding='utf8',newline='')
sources = dict(orig); sources['lib/engine_service.dart']=sha(path)
for name in info['v6_assets']: sources['assets/engine/'+name]=sha(target/'assets/engine'/name)
sources[gradle]=sha(target/gradle)
env=os.environ.copy(); local=root/'localappdata';local.mkdir()
env.update({'JAVA_HOME':'C:/Program Files/Java/jdk-22','ANDROID_HOME':'D:/Android/sdk','ANDROID_SDK_ROOT':'D:/Android/sdk','GRADLE_USER_HOME':'F:/Gradle','LOCALAPPDATA':str(local),'PUB_CACHE':'C:/Users/12648/AppData/Local/Pub/Cache'})
meta={'root':str(root),'source':str(source),'target':str(target),'traceName':trace,'preload':pin,'beforeEngineSha256':hashlib.sha256(before).hexdigest(),'afterEngineSha256':hashlib.sha256(after).hexdigest(),'sourceCount':len(sources),'sameDebugKey':True}
(out/'PREPARE.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
(out/'SOURCES-BEFORE.json').write_text(json.dumps(sources,indent=2),encoding='utf8')
commands={'pub':['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','pub','get','--offline'],
          'analyze':['F:/flutter-sdk/bin/dart.bat','analyze','lib'],
          'build':['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','build','apk','--debug','--target-platform','android-arm64','--no-pub']}
results={}
for name,cmd in commands.items():
    print('RUN '+name,flush=True)
    p=subprocess.run(cmd,cwd=target,env=env,capture_output=True)
    (out/f'{name}.stdout.log').write_bytes(p.stdout);(out/f'{name}.stderr.log').write_bytes(p.stderr)
    results[name]={'exit':p.returncode,'built':b'Built build' in p.stdout or b'Built build' in p.stderr}
    (out/'BUILD.json').write_text(json.dumps(results,indent=2),encoding='utf8')
    if p.returncode or (name=='build' and not results[name]['built']): sys.exit(1)
    print('DONE '+name,flush=True)
assert all(sha(target/rel)==digest for rel,digest in sources.items())
(out/'SOURCES-AFTER.json').write_text(json.dumps({rel:sha(target/rel) for rel in sources},indent=2),encoding='utf8')
apk=target/'build/app/outputs/flutter-apk/app-debug.apk'
assert apk.is_file() and sha(apk)!=sha(old_apk)
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    oldzip=zipfile.ZipFile(old_apk)
    asset_names=['assets/flutter_assets/assets/engine/'+n for n in ['engine_manifest.json','pi.tgz','npm.tgz','lens-assets.tgz','lens-assets-manifest.json']]
    native_names=['lib/arm64-v8a/'+n for n in ['libnode.so','libast_grep.so','libbash.so']]
    assets={n:hashlib.sha256(z.read(n)).hexdigest() for n in asset_names+native_names}
    assert all(z.read(n)==oldzip.read(n) for n in assets)
    oldzip.close()
dest=out/'pipocket-spawn-diagnostic-debug.apk';shutil.copyfile(apk,dest)
assert sha(dest)==sha(apk) and sha(dest)==sha(apk)
tools={'aapt':['D:/Android/sdk/build-tools/36.0.0/aapt.exe','dump','badging',str(dest)],'apksigner':['D:/Android/sdk/build-tools/36.0.0/apksigner.bat','verify','--verbose','--print-certs',str(dest)],'oldsigner':['D:/Android/sdk/build-tools/36.0.0/apksigner.bat','verify','--verbose','--print-certs',str(old_apk)]}
for name,cmd in tools.items():
    p=subprocess.run(cmd,env=env,capture_output=True);(out/(name+'.stdout.log')).write_bytes(p.stdout);(out/(name+'.stderr.log')).write_bytes(p.stderr);assert p.returncode==0,name
badging=(out/'aapt.stdout.log').read_text(errors='replace');assert "package: name='com.pipocket.pipoc.codexlensv6.debug'" in badging
def cert(name):
    return next(line for line in (out/(name+'.stdout.log')).read_text(errors='replace').splitlines() if 'certificate SHA-256 digest:' in line).strip()
assert cert('apksigner')==cert('oldsigner')
verify={'apk':str(dest),'sha256':sha(dest),'bytes':dest.stat().st_size,'package':'com.pipocket.pipoc.codexlensv6.debug','sameSigningCertificate':True,'signingCert':cert('apksigner'),'assetsMatchV6':assets,'zipTest':'ok','traceName':trace,'preload':pin,'sourceHashesUnchanged':True}
(out/'APK-VERIFY.json').write_text(json.dumps(verify,indent=2),encoding='utf8')
print(json.dumps(verify,indent=2),flush=True)
