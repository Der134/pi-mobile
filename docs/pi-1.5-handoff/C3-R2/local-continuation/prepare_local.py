import hashlib, json, pathlib, subprocess, tempfile, tarfile, shutil, os, time
ROOT=pathlib.Path(r'F:\workspace\pi-mobile')
HAND=ROOT/'docs/pi-1.5-handoff'
OUT=HAND/'C3-R2/local-continuation'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def run(name,args,cwd,env=None,allow_fail=False):
 t=time.time()
 p=subprocess.run([str(x) for x in args],cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (OUT/(name+'.stdout')).write_bytes(p.stdout)
 (OUT/(name+'.stderr')).write_bytes(p.stderr)
 with (OUT/'commands.jsonl').open('a',encoding='utf8') as f: f.write(json.dumps({'name':name,'argv':list(map(str,args)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.time()-t,3)},ensure_ascii=False)+'\n')
 print(name,'exit',p.returncode,flush=True)
 if p.returncode and not allow_fail: raise RuntimeError(name)
 return p
def main():
 if (OUT/'temp-path.txt').exists(): raise RuntimeError('existing run: do not overwrite')
 for repo,name in [(ROOT,'root'),(ROOT/'pipocket','app')]:
  run(name+'-head',['git','rev-parse','HEAD'],repo)
  run(name+'-status',['git','status','--short','--untracked-files=normal'],repo)
  run(name+'-tracked',['git','status','--porcelain','--untracked-files=no'],repo)
 if (OUT/'app-head.stdout').read_text().strip()!='7182ed947b97aba909dd39858d0ac0455b53262f': raise RuntimeError('app HEAD drift')
 if (OUT/'app-tracked.stdout').read_bytes().strip(): raise RuntimeError('tracked app changes need comparison')
 manifests=[(HAND/'C3',HAND/'C3/SHA256.json','c3'),(HAND/'lead/W4-followup',HAND/'lead/W4-followup/SHA256.json','w4')]
 for base,path,name in manifests:
  entries=json.loads(path.read_text(encoding='utf-8-sig')); result=[]
  for e in entries:
   p=base/e['path']; actual=sha(p) if p.is_file() else None
   result.append({'path':e['path'],'expected':e['sha256'],'actual':actual,'match':actual==e['sha256'].lower()})
  (OUT/(name+'-input-check.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
  if any(not e['match'] for e in result): raise RuntimeError(name+' input mismatch')
 orig=json.loads((HAND/'C3-R2/SHA256.json').read_text(encoding='utf8'))
 check=[]
 for e in orig['outputs']:
  p=HAND/'C3-R2'/e['path']; actual=sha(p) if p.is_file() else None
  check.append({'path':e['path'],'expected':e['sha256'],'actual':actual,'match':actual==e['sha256'].lower()})
 (OUT/'c3r2-output-check.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
 if any(not e['match'] for e in check): raise RuntimeError('C3-R2 output mismatch')
 asset=HAND/'W3/candidate/app/assets/engine/pi.tgz'
 patches=[HAND/'W3/W3-text.patch',HAND/'W4/patches/app-proto/app-proto.patch',HAND/'lead/W4-followup/stable-fixes.patch',HAND/'C3/status-tests.patch',HAND/'C1/patches/C1-v1-stable-partial-tool-results.patch',HAND/'lead/C1-review/replay-input-guard.patch']
 expected={asset:'65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c',patches[1]:'ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282',patches[4]:'e8bacb4737f27c4c831cf5f5a8361dda6a90ccf95fc0f38cb0f29c2c49c8cfe1'}
 for p,h in expected.items():
  if sha(p)!=h: raise RuntimeError('input digest mismatch '+str(p))
 temp=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-local-',dir=r'C:\Users\12648\AppData\Local\Temp'))
 (OUT/'temp-path.txt').write_text(str(temp),encoding='utf8')
 repo=temp/'repo';repo.mkdir()
 run('archive',['git','archive','--format=tar','--output='+str(temp/'tracked.tar'),'HEAD'],ROOT/'pipocket')
 with tarfile.open(temp/'tracked.tar') as tar:
  for m in tar.getmembers():
   if pathlib.PurePosixPath(m.name).name.lower()=='auth.json' or m.issym() or m.islnk() or '..' in pathlib.PurePosixPath(m.name).parts: raise RuntimeError('unsafe tracked archive')
  tar.extractall(repo,filter='data')
 for i,p in enumerate(patches):
  run('patch-%s-check'%i,['git','apply','--check',p],repo)
  run('patch-%s-apply'%i,['git','apply',p],repo)
  if i==0: shutil.copyfile(asset,repo/'app/assets/engine/pi.tgz')
 manifest=json.loads((repo/'app/assets/engine/engine_manifest.json').read_text(encoding='utf8'))
 if manifest.get('assetVersion')!=13 or manifest.get('piVersion')!='1.5.0': raise RuntimeError('manifest')
 locksrc=ROOT/'pipocket/app/pubspec.lock'
 shutil.copyfile(locksrc,repo/'app/pubspec.lock')
 old=(HAND/'C3/pubspec-tested.lock').read_bytes(); new=locksrc.read_bytes()
 (OUT/'lock-check.json').write_text(json.dumps({'shared':sha(locksrc),'old_tested':sha(HAND/'C3/pubspec-tested.lock'),'normalized_equal':new.replace(b'\r\n',b'\n')==old.replace(b'\r\n',b'\n')},indent=2),encoding='utf8')
 ins=[asset,*patches,HAND/'lead/W4-followup/startup-candidate.patch',HAND/'C3-R2/SHA256.json',HAND/'lead/C3-R2-review/environment_probe.dart',HAND/'C3/fixed-npm.tgz',locksrc]
 (OUT/'input-hashes.json').write_text(json.dumps([{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in ins],indent=2),encoding='utf8')
 print('prepared',temp,'manifest',manifest,flush=True)
if __name__=='__main__': main()
