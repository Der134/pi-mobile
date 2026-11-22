import os,sys,json,hashlib,subprocess,shutil,tarfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SHARED=Path('F:/workspace/pi-mobile')
OUT=ROOT/'delivery'
OUT.mkdir(exist_ok=True)
(OUT/'logs').mkdir(exist_ok=True)
def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,value):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
def run(name,args,cwd=SHARED,env=None,timeout=180):
 start=time.time(); meta={'name':name,'command':list(map(str,args)),'cwd':str(cwd),'start':start}
 save('logs/'+name+'.command.json',meta)
 with (OUT/'logs'/f'{name}.stdout').open('wb') as o,(OUT/'logs'/f'{name}.stderr').open('wb') as e:
  try: r=subprocess.run(args,cwd=cwd,env=env,stdout=o,stderr=e,timeout=timeout);meta['exitCode']=r.returncode
  except subprocess.TimeoutExpired: meta['exitCode']=None;meta['timeoutSeconds']=timeout
 meta['elapsedSeconds']=time.time()-start;save('logs/'+name+'.command.json',meta)
 with (OUT/'commands.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(meta,ensure_ascii=False)+'\n')
 return meta
def snapshot(stage):
 for repo in ['', 'pipocket']:
  label=repo or 'root'
  for action,args in [('head',['rev-parse','HEAD']),('status',['status','--porcelain=v1','-uall'])]:
   r=run(stage+'-'+label+'-'+action,['git',*args],SHARED/repo);assert r['exitCode']==0
def inputs():
 paths=[SHARED/x for x in ['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-dispatch-v3-2026-11-04.md']]
 for folder in ['W0-F','W1','W3','W4','W4-review','lead/W4-followup','lead/W1-corrections']:
  paths.extend(p for p in (SHARED/'docs/pi-1.5-handoff'/folder).rglob('*') if p.is_file() and p.name.lower()!='auth.json')
 for name in ['lead/W1-review.md','lead/W4-acceptance.md','lead/W4-fix-dispatch-2026-11-05.md']:
  paths.append(SHARED/'docs/pi-1.5-handoff'/name)
 save('INPUTS.json',[{'path':p.relative_to(SHARED).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(set(paths))])
 base=SHARED/'docs/pi-1.5-handoff/lead/W4-followup'
 checks=[]
 for row in json.loads((base/'SHA256.json').read_text(encoding='utf-8-sig')):
  p=base/row['path'];actual=digest(p) if p.exists() else None
  checks.append({**row,'actual':actual,'match':actual==row['sha256']})
 save('followup-input-verification.json',checks)
 print('followup verified',sum(r['match'] for r in checks),'/',len(checks));print([r for r in checks if not r['match']])
def assemble():
 repo=SHARED/'pipocket'; dest=ROOT/'baseline';dest.mkdir(exist_ok=True)
 r=run('tracked-list',['git','ls-files','-z','app','tools'],repo);assert r['exitCode']==0
 paths=(OUT/'logs/tracked-list.stdout').read_bytes().decode().split('\0');records=[]
 for rel in filter(None,paths):
  p=repo/rel
  if p.name.lower()=='auth.json':continue
  q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
  records.append({'path':rel,'sha256':digest(p),'copiedSha256':digest(q)})
 save('tracked-source.json',records)
 for label,patch in [('w3','W3/W3-text.patch'),('w4-v2','W4/patches/app-proto/app-proto.patch'),('lead-stable','lead/W4-followup/stable-fixes.patch')]:
  p=SHARED/'docs/pi-1.5-handoff'/patch
  if label=='w4-v2':assert digest(p)=='ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282'
  for action in ['check','apply']:
   args=['git','-c','core.autocrlf=false','apply']+(['--check'] if action=='check' else [])+[str(p)]
   r=run(label+'-'+action,args,dest);assert r['exitCode']==0,(label,action)
  if label=='w3':shutil.copyfile(SHARED/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz',dest/'app/assets/engine/pi.tgz')
  manifest=json.loads((dest/'app/assets/engine/engine_manifest.json').read_text(encoding='utf-8-sig'))
  save('baseline-'+label+'.json',{'manifest':manifest,'piSha256':digest(dest/'app/assets/engine/pi.tgz'),'patchSha256':digest(p)})
  assert manifest['assetVersion']==13 and manifest['piVersion']=='1.5.0'
  assert digest(dest/'app/assets/engine/pi.tgz')=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
 for version,archive in [('150',dest/'app/assets/engine/pi.tgz'),('130',repo/'app/assets/engine/pi.tgz')]:
  d=ROOT/('engine'+version);d.mkdir(exist_ok=True)
  with tarfile.open(archive) as t:t.extractall(d,filter='data')
 print('baseline ready',dest)
if __name__=='__main__':
 if sys.argv[1]=='init':snapshot('start');inputs();assemble()
 elif sys.argv[1]=='read':
  p=SHARED/sys.argv[2];lines=p.read_text(encoding='utf-8-sig').splitlines();a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else len(lines)
  print('\n'.join(f'{i+1}: {x}' for i,x in enumerate(lines) if a<=i+1<=b))
