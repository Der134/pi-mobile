import json,os,pathlib,subprocess,sys
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration')
root=pathlib.Path(json.loads((out/'WORK-ROOT.json').read_text())['root'])
app=root/'source/app'
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
args=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub',sys.argv[2] if len(sys.argv)>2 else 'test/runtime/owned_pipe_stop_test.dart','--reporter','expanded']
p=subprocess.run(args,cwd=app,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
data={'args':args,'exit':p.returncode,'stdout':p.stdout}
(out/('OWNED-PIPE-'+sys.argv[1]+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(data,ensure_ascii=False))
