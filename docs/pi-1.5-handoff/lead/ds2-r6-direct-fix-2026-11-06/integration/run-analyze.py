import hashlib,json,os,pathlib,shutil,subprocess
OUT=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration')
root=pathlib.Path(json.loads((OUT/'WORK-ROOT.json').read_text())['root'])
app=root/'source/app'
origin=pathlib.Path('D:/PiAndroidTemp/workspaces/lead-ui-probe-973396fcfbcb/source/app')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(app/'pubspec.lock')==sha(origin/'pubspec.lock')
assert sha(app/'pubspec.yaml')==sha(origin/'pubspec.yaml')
cfg=origin/'.dart_tool/package_config.json'
(app/'.dart_tool').mkdir(exist_ok=True)
shutil.copyfile(cfg,app/'.dart_tool/package_config.json')
args=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','analyze']
p=subprocess.run(args,cwd=app,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
out={'args':args,'exit':p.returncode,'stdout':p.stdout,'sourcePackageConfigSha256':sha(cfg),'pubspecLockSha256':sha(app/'pubspec.lock'),'pubspecSha256':sha(app/'pubspec.yaml'),'dependencyNote':'Package configuration was copied from previous leader build with identical pubspec inputs; package cache is read from its existing D root. No new dependency resolution was performed.'}
(OUT/'ANALYZE.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'exit':p.returncode,'stdout':p.stdout[-1000:]}))
