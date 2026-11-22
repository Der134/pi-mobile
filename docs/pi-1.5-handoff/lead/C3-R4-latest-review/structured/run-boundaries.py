from pathlib import Path
import json,subprocess,time,sys

out=Path(__file__).resolve().parent
variant=Path(json.loads((out/'variant-inputs.json').read_text(encoding='utf8'))['variant'])
if len(sys.argv)>1 and sys.argv[1]=='proposal':variant=variant.parent/'variant-linear-proposal'
output=out/('boundary-linear-proposal-results.json' if len(sys.argv)>1 else 'boundary-results.json')
(variant/'boundary-probe.dart').write_bytes((out/'boundary-probe.dart').read_bytes())
records=[]
for kind in ['plain','escaped']:
    for count in ([30,60,100,1000] if len(sys.argv)>1 else [30,60,100]):
        args=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run',str(variant/'boundary-probe.dart'),kind,str(count)]
        start=time.monotonic()
        try:
            p=subprocess.run(args,cwd=variant,capture_output=True,timeout=2)
            record={'args':args,'kind':kind,'backslashes':count,'exit':p.returncode,'timedOut':False,'wallSeconds':time.monotonic()-start,'stdout':p.stdout.decode('utf8'),'stderr':p.stderr.decode('utf8')}
        except subprocess.TimeoutExpired as e:
            record={'args':args,'kind':kind,'backslashes':count,'exit':None,'timedOut':True,'wallSeconds':time.monotonic()-start,'stdout':(e.stdout or b'').decode('utf8'),'stderr':(e.stderr or b'').decode('utf8')}
        records.append(record)
        output.write_text(json.dumps(records,indent=2),encoding='utf8')
        print(json.dumps(record),flush=True)
