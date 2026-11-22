from pathlib import Path
import datetime,json,os,subprocess,sys
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'WORK.json').read_text())['root'])
label=sys.argv[1]
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(PYTHONPATH=str(work/'delivery/tools'),TEMP=str(work/'tests-temp'),TMP=str(work/'tests-temp'))
cmd=[sys.executable,'-B','-m','ds3r1.cli','negatives','--out',str(out/(label+'.json'))]
started=datetime.datetime.now().astimezone().isoformat()
r=subprocess.run(cmd,cwd=work/'delivery',env=env,capture_output=True,timeout=180)
(out/(label+'.stdout')).write_bytes(r.stdout);(out/(label+'.stderr')).write_bytes(r.stderr)
(out/(label+'-command.json')).write_text(json.dumps({'argv':cmd,'cwd':str(work/'delivery'),'startedAt':started,'exit':r.returncode,'scope':'Copied scripts, no real device actions'},indent=2),encoding='utf8')
print(json.dumps({'exit':r.returncode,'tail':r.stdout.decode('utf8',errors='replace')[-1500:]}))
