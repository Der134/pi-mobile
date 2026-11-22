from run import *
import re
H=SHARED/'docs/pi-1.5-handoff';stages=[H/'C3-R2/status-tests.patch',H/'lead/W4-followup/startup-candidate.patch',H/'C3-R2/local-continuation/startup-retry-experimental.patch']
records=[]
for name,patches in [('C3-status',[stages[0]]),('lead-startup',[stages[1]]),('C3-status-lead-startup-C3-experimental',stages)]:
 dest=ROOT/('combination-'+name);dest.mkdir();paths=set()
 for p in patches:
  for m in re.findall(r'^--- a/(.+)$',p.read_text(encoding='utf8'),re.M):paths.add(m.rstrip('\r'))
 for rel in paths:
  p=ROOT/'baseline'/rel
  if p.exists():q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
 for i,p in enumerate(patches):
  results=[]
  for action in ['check','apply']:
   result=run('combination-'+name+'-'+str(i)+'-'+action,['git','-c','core.autocrlf=true','apply']+(['--check'] if action=='check' else [])+[str(p)],dest);results.append(result)
   if result['exitCode']!=0:break
  records.append({'combination':name,'patch':p.relative_to(SHARED).as_posix(),'sha256':digest(p),'results':results,'runtimeTested':False})
  if results[-1]['exitCode']!=0:break
save('COMBINATIONS.json',{'main63Suite':'C1 R2 product + tests, W3 13/1.5.0 only; no C3 status/startup/C2 replacement','checks':records,'C2R4':{'readmeSha256':digest(H/'C2-R4/README.md'),'interfaceSha256':digest(H/'C2-R4/c3-interface.json'),'included':False},'C3R3FilesAtRead':[p.relative_to(H/'C3-R3').as_posix() for p in (H/'C3-R3').rglob('*') if p.is_file()]})
print([(r['combination'],[x['exitCode'] for x in r['results']]) for r in records])
