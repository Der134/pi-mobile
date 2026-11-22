from pathlib import Path
import datetime,json,os,subprocess,time
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
tmp=WORK/'final-tests-temp';tmp.mkdir(exist_ok=True);env.update(TEMP=str(tmp),TMP=str(tmp))
commands=[('final-analyze',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','analyze']),('data-safety',['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--reporter','expanded','--concurrency=1','test/runtime/data_safety_test.dart'])]
rows=[]
for tag,argv in commands:
    started=datetime.datetime.now().astimezone().isoformat();tick=time.monotonic()
    p=subprocess.run(argv,cwd=WORK/'repo/app',env=env,capture_output=True,timeout=120)
    (OUT/(tag+'.stdout')).write_bytes(p.stdout);(OUT/(tag+'.stderr')).write_bytes(p.stderr)
    row={'name':tag,'argv':argv,'cwd':str(WORK/'repo/app'),'startedAt':started,'seconds':time.monotonic()-tick,'exit':p.returncode}
    if tag=='final-analyze':row['noIssuesText']='No issues found!' in p.stdout.decode('utf8',errors='replace')
    rows.append(row)
    (OUT/'FINAL-CHECKS.json').write_text(json.dumps({'commands':rows},indent=2),encoding='utf8')
    print(json.dumps(row),flush=True)
