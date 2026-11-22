from pathlib import Path
import hashlib,json,os,shutil,tempfile

evidence=Path(__file__).resolve().parent
repo=evidence.parents[1]/'pipocket'
source=repo/'app'
root=Path(tempfile.mkdtemp(prefix='pipocket-device-1b-'))
app=root/'app';app.mkdir()
shutil.copytree(source/'lib',app/'lib')
shutil.copytree(source/'android',app/'android',ignore=shutil.ignore_patterns('build','.gradle','.gradle*','key.properties','local.properties','.cxx'))
shutil.copyfile(evidence/'probe_main.dart',app/'lib/probe_main.dart')
(app/'assets/engine').mkdir(parents=True)
for p in (source/'assets/engine').glob('*.so*'):shutil.copyfile(p,app/'assets/engine'/p.name)
shutil.copyfile(evidence/'fixed_engine.cjs',app/'assets/fixed_engine.cjs')
pubspec=(source/'pubspec.yaml').read_text(encoding='utf-8').split('\nflutter:\n')[0]
(app/'pubspec.yaml').write_text(pubspec+'\nflutter:\n  uses-material-design: true\n  assets:\n    - assets/engine/\n    - assets/fixed_engine.cjs\n',encoding='utf-8')
for name in ['pubspec.lock','.flutter-plugins-dependencies','.metadata','analysis_options.yaml']:
 if (source/name).exists():shutil.copyfile(source/name,app/name)
(app/'.dart_tool').mkdir()
config=json.loads((source/'.dart_tool/package_config.json').read_text())
for package in config['packages']:
 if package['name']=='pipocket':package['rootUri']=app.as_uri()+'/'
(app/'.dart_tool/package_config.json').write_text(json.dumps(config))
shutil.copyfile(source/'.dart_tool/package_graph.json',app/'.dart_tool/package_graph.json')
gradle=app/'android/app/build.gradle.kts';s=gradle.read_text(encoding='utf-8')
s=s.replace('applicationId = "com.pipocket.pipoc"','applicationId = "com.pipocket.probe1b"')
start=s.index('    signingConfigs {');end=s.index('    // 合并为单 App',start)
s=s[:start]+'''    buildTypes {
        release {
            signingConfig = signingConfigs.getByName("debug")
            isDebuggable = true
        }
    }

'''+s[end:]
gradle.write_text(s,encoding='utf-8')
for variant in ['main','debug','profile']:
 p=app/f'android/app/src/{variant}/AndroidManifest.xml'
 if not p.exists():continue
 s=p.read_text(encoding='utf-8').replace('xmlns:android="http://schemas.android.com/apk/res/android"','xmlns:android="http://schemas.android.com/apk/res/android" xmlns:tools="http://schemas.android.com/tools"')
 s=s.replace('<uses-permission android:name="android.permission.INTERNET"/>','<uses-permission android:name="android.permission.INTERNET" tools:node="remove"/>')
 s=s.replace('android:label="@string/app_name"','android:label="PiPocket 1B Probe"')
 p.write_text(s,encoding='utf-8')
(app/'android/local.properties').write_text('sdk.dir=D:/Android/sdk\nflutter.sdk=F:/flutter-sdk\n')
with (app/'android/gradle.properties').open('a') as f:
 f.write('\norg.gradle.java.home=C:/Program Files/Java/jdk-22\norg.gradle.daemon=false\n')
manifest={}
for base in ['lib','android/app/src/main/kotlin']:
 for p in (source/base).rglob('*'):
  if p.is_file():
   rel=p.relative_to(source).as_posix()
   manifest[rel]={'source':hashlib.sha256(p.read_bytes()).hexdigest(),'copy':hashlib.sha256((app/rel).read_bytes()).hexdigest()}
assert all(v['source']==v['copy'] for v in manifest.values())
(evidence/'source-manifest.json').write_text(json.dumps(manifest,indent=2))
(evidence/'build-location.json').write_text(json.dumps({'root':str(root),'app':str(app),'package':'com.pipocket.probe1b'},indent=2))
print(json.dumps({'app':str(app),'production_files_unchanged':len(manifest)}))
