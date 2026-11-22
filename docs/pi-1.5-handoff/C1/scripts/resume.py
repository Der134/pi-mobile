import sys,tarfile,json,shutil
sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from run import *
dest=ROOT/'baseline'
for label,rel in [('w4-v2','W4/patches/app-proto/app-proto.patch'),('lead-stable','lead/W4-followup/stable-fixes.patch')]:
 p=SHARED/'docs/pi-1.5-handoff'/rel
 for action in ['check','apply']:
  r=run(label+'-crlf-'+action,['git','-c','core.autocrlf=true','apply']+(['--check'] if action=='check' else [])+[str(p)],dest);assert r['exitCode']==0
 save('baseline-'+label+'.json',{'manifest':json.loads((dest/'app/assets/engine/engine_manifest.json').read_text()),'piSha256':digest(dest/'app/assets/engine/pi.tgz'),'patchSha256':digest(p)})
for v,p in [('150',dest/'app/assets/engine/pi.tgz'),('130',SHARED/'pipocket/app/assets/engine/pi.tgz')]:
 d=ROOT/('engine'+v);d.mkdir(exist_ok=True)
 with tarfile.open(p) as t:t.extractall(d,filter='data')
print('ready')
