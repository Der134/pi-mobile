import sys,os,json,hashlib,subprocess,pathlib,shutil,datetime,tarfile
from concurrent.futures import ThreadPoolExecutor
root=pathlib.Path(__file__).parent;shared=pathlib.Path('F:/workspace/pi-mobile');handoff=shared/'docs/pi-1.5-handoff';out=root/'delivery';out.mkdir(exist_ok=True);(out/'logs').mkdir(exist_ok=True)
sha=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(name,x):
 p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def run(name,args,cwd=shared,timeout=60,env=None):
 start=datetime.datetime.now(datetime.timezone.utc).isoformat();p=subprocess.run(list(map(str,args)),cwd=cwd,capture_output=True,timeout=timeout,env=env)
 (out/'logs'/f'{name}.stdout').write_bytes(p.stdout);(out/'logs'/f'{name}.stderr').write_bytes(p.stderr);save('logs/'+name+'.json',{'command':list(map(str,args)),'cwd':str(cwd),'startUtc':start,'exitCode':p.returncode});return p
if __name__=='__main__':
 for repo,label in [(shared,'root'),(shared/'pipocket','app')]:
  for kind,args in [('head',['rev-parse','HEAD']),('status',['status','--porcelain=v1','-uall'])]:assert run('start-'+label+'-'+kind,['git',*args],repo).returncode==0
 inputs=[]
 for folder in ['C1-R3','C1-R4','lead/C1-R3-review']:
  d=handoff/folder
  for p in sorted(d.rglob('*')):
   if p.is_file():assert p.name.lower()!='auth.json';inputs.append({'path':p.relative_to(shared).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
 for name in ['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md']:
  p=shared/name;inputs.append({'path':name,'sha256':sha(p),'bytes':p.stat().st_size});q=out/'inputs'/name;q.parent.mkdir(exist_ok=True);shutil.copyfile(p,q)
 save('INPUTS.json',inputs)
 checks=[]
 for folder in ['C1-R3','C1-R4']:
  d=handoff/folder;rows=json.loads((d/'SHA256.json').read_text(encoding='utf8'))
  with ThreadPoolExecutor(max_workers=8) as pool:actual=list(pool.map(lambda x:sha(d/x['path']),rows))
  bad=[{'path':x['path'],'expected':x['sha256'],'actual':v} for x,v in zip(rows,actual) if x['sha256']!=v]
  checks.append({'folder':folder,'manifestSha256':sha(d/'SHA256.json'),'count':len(rows),'bad':bad})
 save('MANIFEST-CHECK.json',checks);assert all(not x['bad'] for x in checks)
 # Read only delivered archives, never the previous denied temporary roots.
 for archive,dest in [(handoff/'W3/candidate/app/assets/engine/pi.tgz',root/'engine'),(handoff/'C1-R4/archives/pi-official.tgz',root/'official')]:
  with tarfile.open(archive) as t:t.extractall(dest,filter='data')
 # Rebuild the App patch chain without repeating unchanged runtime/test suites.
 dest=root/'baseline';dest.mkdir();records=json.loads((handoff/'C1/tracked-source.json').read_text(encoding='utf8'))
 for x in records:
  p=shared/'pipocket'/x['path'];assert p.name.lower()!='auth.json' and sha(p)==x['sha256'];q=dest/x['path'];q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
 stages=[('W3','W3/W3-text.patch',False),('W4','W4/patches/app-proto/app-proto.patch',True),('stable','lead/W4-followup/stable-fixes.patch',True),('C1v1','C1/patches/C1-v1-stable-partial-tool-results.patch',False),('guard','C1-R2/patches/replay-input-guard.patch',True),('R2-product','C1-R2/patches/C1-R2-chat-reducer.patch',True),('R2-tests','C1-R2/patches/C1-R2-tests.patch',True)]
 chain=[]
 for label,rel,crlf in stages:
  p=handoff/rel
  for action in ['check','apply']:assert run(label+'-'+action,['git','-c','core.autocrlf='+str(crlf).lower(),'apply']+(['--check'] if action=='check' else [])+[p],dest).returncode==0
  if label=='W3':shutil.copyfile(handoff/'W3/candidate/app/assets/engine/pi.tgz',dest/'app/assets/engine/pi.tgz')
  manifest=json.loads((dest/'app/assets/engine/engine_manifest.json').read_text(encoding='utf-8-sig'));asset=sha(dest/'app/assets/engine/pi.tgz');assert manifest=={'assetVersion':13,'piVersion':'1.5.0'} and asset=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c';chain.append({'stage':label,'patch':rel,'patchSha256':sha(p),'manifest':manifest,'assetSha256':asset})
 save('BASELINE-CHAIN.json',chain)
 seven=json.loads((handoff/'C1-R3/SEVEN-FILES-VERIFY.json').read_text());assert all(sha(dest/x['path'])==x['afterSha256'] for x in seven);save('SEVEN-FILES.json',seven)
 (root/'runtime/home').mkdir(parents=True);(root/'runtime/agent/extensions').mkdir(parents=True);(root/'runtime/cwd').mkdir();(root/'runtime/tmp').mkdir()
 save('SETUP.json',{'root':str(root),'timeUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'appSourceUnchangedFromR3':True,'repeatedAppChecks':0,'owner':'new followup root only; all earlier denied directories untouched','engineArchiveSha256':sha(handoff/'W3/candidate/app/assets/engine/pi.tgz')})
 print('manifest checks',[(x['folder'],x['count']) for x in checks]);print('isolated chain ready')
