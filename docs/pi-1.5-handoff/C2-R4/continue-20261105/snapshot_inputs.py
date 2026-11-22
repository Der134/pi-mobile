import hashlib,json,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
root=out.parents[3]
paths=[root/'docs/pi-1.5-handoff/C2-R4/resume-20261105/SHA256.json',root/'docs/pi-1.5-handoff/C2-R4/resume-20261105/REPORT.md',root/'docs/pi-1.5-handoff/lead/C3-R2-review/REVIEW.md',root/'docs/pi-1.5-handoff/C3-R3/REPORT.md',root/'docs/pi-1.5-handoff/C3-R3/DEPENDENCIES.md']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inputs=[{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in paths]
commands=[]
for name,repo in [('root',root),('app',root/'pipocket')]:
 for sub,args in [('head',['rev-parse','HEAD']),('tracked-status',['status','--porcelain=v1','--untracked-files=no'])]:
  argv=['git','-C',str(repo)]+args
  p=subprocess.run(argv,capture_output=True,timeout=60)
  (out/(f'final-{name}-{sub}.stdout')).write_bytes(p.stdout)
  (out/(f'final-{name}-{sub}.stderr')).write_bytes(p.stderr)
  commands.append({'name':name+'-'+sub,'argv':argv,'cwd':str(root),'exit':p.returncode})
(out/'input-hashes.json').write_text(json.dumps(inputs,indent=2)+'\n',encoding='utf8')
(out/'repository-commands.json').write_text(json.dumps(commands,indent=2)+'\n',encoding='utf8')
print(json.dumps({'inputs':len(inputs),'commands':commands},indent=2))
if any(x['exit'] for x in commands):raise SystemExit(1)
