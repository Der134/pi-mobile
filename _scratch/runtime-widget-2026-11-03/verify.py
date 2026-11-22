import pathlib,json,hashlib,zipfile
p=pathlib.Path(__file__).resolve().parent
ws=p.parent.parent
records={}
for case in ['cross','sessions','workspace']:
 logs=sorted(p.glob(case+'-*.log'),key=lambda f:int(f.stem.split('-')[-1]))
 passed=[f for f in logs if f'ASSERT_CASE_OK {case}' in f.read_text(encoding='utf-8') and 'All tests passed!' in f.read_text(encoding='utf-8') and 'CLEANUP done' in f.read_text(encoding='utf-8')]
 assert passed,case
 records[case]={'successful_runs':len(passed),'latest_success_log':passed[-1].name,'failed_or_incomplete_logs':[f.name for f in logs if f not in passed]}
with zipfile.ZipFile('C:/Users/12648/Desktop/PiPocket-Review-Packs/PiPocket-Review-2-Code.zip') as z:
 names=[n for n in z.namelist() if n.startswith('app/lib/') and n.endswith('.dart')]
 assert all((ws/'pipocket'/n).read_bytes()==z.read(n) for n in names)
result={'kind':'Flutter widget tests with test-only title Spacer adaptation; real local Dart children; controlled time/IO',
 'cases':records,'production_dart_equal_zip':len(names),'fixtures_sha256':{f:hashlib.sha256((p/f).read_bytes()).hexdigest() for f in ['run.py','widget_test.dart','child.dart','process_adapter.dart','engine_setup.dart']}}
(p/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
