import json,os,pathlib,subprocess
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration')
root=pathlib.Path(json.loads((out/'WORK-ROOT.json').read_text())['root'])
app=root/'source/app'
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
commands=[['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','test/runtime/data_safety_test.dart','--reporter','expanded'],['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','test/logic/safe_owned_paths_test.dart']]
result=[]
for args in commands:
    p=subprocess.run(args,cwd=app,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
    result.append({'args':args,'exit':p.returncode,'stdout':p.stdout})
    if p.returncode: break
(out/'REGRESSIONS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps([{'args':r['args'],'exit':r['exit']} for r in result]))
