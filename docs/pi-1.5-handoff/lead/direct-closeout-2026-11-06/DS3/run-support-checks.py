from pathlib import Path
import datetime,json,os,subprocess,sys
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'WORK.json').read_text())['root'])
tree=work/'delivery'
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(PYTHONPATH=str(tree/'tools'),TEMP=str(work/'tests-temp'),TMP=str(work/'tests-temp'),PYTHONDONTWRITEBYTECODE='1')
mode=sys.argv[1]
if mode=='support':
    commands=[('TIMESTAMP', [sys.executable,'-B',str(tree/'tools/check-timestamp-binding.py'),str(out/'TIMESTAMP.json')]),
              ('FOCUS', [sys.executable,'-B',str(tree/'tools/check-focus-parser.py'),str(out/'FOCUS.json')]),
              ('STATIC', [sys.executable,'-B',str(tree/'tools/check-static-safety.py'),str(out/'STATIC.json')]),
              ('ARCHIVED', [sys.executable,'-B','-m','ds3r1.cli','archived-probe','--out',str(out/'ARCHIVED.json')])]
elif mode=='cli':
    commands=[('CLI', [sys.executable,'-B',str(tree/'tools/check-cli-entry.py'),str(out/'CLI.json')])]
else:raise ValueError(mode)
rows=[]
for label,cmd in commands:
    r=subprocess.run(cmd,cwd=tree,env=env,capture_output=True,timeout=300)
    (out/(label+'.stdout')).write_bytes(r.stdout);(out/(label+'.stderr')).write_bytes(r.stderr)
    rows.append({'label':label,'argv':cmd,'cwd':str(tree),'exit':r.returncode,'stdoutTail':r.stdout.decode('utf8',errors='replace')[-1200:]})
(out/(mode.upper()+'-COMMANDS.json')).write_text(json.dumps({'scope':'Own copied source, no device; PowerShell wrapper is not executed or retried','commands':rows},indent=2),encoding='utf8')
print(json.dumps([{'label':r['label'],'exit':r['exit'],'stdoutTail':r['stdoutTail']} for r in rows]))
