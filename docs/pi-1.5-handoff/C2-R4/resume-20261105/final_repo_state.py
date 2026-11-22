import subprocess,json
from pathlib import Path
out=Path(__file__).resolve().parent
root=out.parents[3]
rows=[]
for name,path in [('project',root),('app',root/'pipocket')]:
 for kind,args in [('head',['rev-parse','HEAD']),('tracked-status',['status','--porcelain=v1','--untracked-files=no']),('status',['status','--porcelain=v1'])]:
  c=['git','-C',str(path)]+args
  p=subprocess.run(c,capture_output=True)
  (out/('final-'+name+'-'+kind+'.stdout')).write_bytes(p.stdout)
  (out/('final-'+name+'-'+kind+'.stderr')).write_bytes(p.stderr)
  rows.append({'repository':name,'cwd':str(path),'argv':c,'exit':p.returncode})
(out/'final-repository-commands.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
print(json.dumps(rows,indent=2))
