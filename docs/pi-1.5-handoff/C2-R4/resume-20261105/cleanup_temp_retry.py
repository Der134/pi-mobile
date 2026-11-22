import json,os,shutil,stat,tempfile,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
p=Path((out/'task-path.txt').read_text(encoding='utf8').strip())
if p.resolve().parent!=Path(tempfile.gettempdir()).resolve() or not p.name.startswith('pipocket-c2-r4-resume-'):raise SystemExit('unsafe path')
errors=[]
def fix(func,path,exc):
 try:
  os.chmod(path,stat.S_IWRITE|stat.S_IREAD)
  func(path)
 except Exception as e:
  errors.append({'path':path,'error':repr(e),'function':str(func)})
try:shutil.rmtree(p,onerror=fix)
except Exception as e:errors.append({'path':str(p),'error':repr(e)})
result={'path':str(p),'removed':not p.exists(),'errors':errors}
(out/'cleanup-temp-retry.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps({'removed':result['removed'],'error_count':len(errors),'first_errors':errors[:5]},indent=2))
