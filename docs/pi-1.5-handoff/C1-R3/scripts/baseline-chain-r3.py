from run import *
H=SHARED/'docs/pi-1.5-handoff';dest=ROOT/'baseline-chain-r3';dest.mkdir(exist_ok=False)
tracked=json.loads((H/'C1/tracked-source.json').read_text(encoding='utf8'))
for x in tracked:
 p=SHARED/'pipocket'/x['path'];assert p.name.lower()!='auth.json';assert digest(p)==x['sha256'];q=dest/x['path'];q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
stages=[('W3',H/'W3/W3-text.patch',False),('W4v2',H/'W4/patches/app-proto/app-proto.patch',True),('stable',H/'lead/W4-followup/stable-fixes.patch',True),('C1v1',H/'C1/patches/C1-v1-stable-partial-tool-results.patch',False),('guard',H/'C1-R2/patches/replay-input-guard.patch',True),('R2-product',H/'C1-R2/patches/C1-R2-chat-reducer.patch',True),('R2-tests',H/'C1-R2/patches/C1-R2-tests.patch',True)]
rows=[]
for name,p,crlf in stages:
 commands=[]
 for action in ['check','apply']:
  result=run('baseline-chain-'+name+'-'+action,['git','-c','core.autocrlf='+str(crlf).lower(),'apply']+(['--check'] if action=='check' else [])+[str(p)],dest);commands.append(result);assert result['exitCode']==0
 if name=='W3':shutil.copyfile(H/'W3/candidate/app/assets/engine/pi.tgz',dest/'app/assets/engine/pi.tgz')
 manifest=json.loads((dest/'app/assets/engine/engine_manifest.json').read_text(encoding='utf-8-sig'));pi=digest(dest/'app/assets/engine/pi.tgz');assert manifest=={'assetVersion':13,'piVersion':'1.5.0'} and pi=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
 rows.append({'stage':name,'patch':p.relative_to(SHARED).as_posix(),'sha256':digest(p),'commands':commands,'manifest':manifest,'manifestSha256':digest(dest/'app/assets/engine/engine_manifest.json'),'piSha256':pi})
for x in json.loads((OUT/'SEVEN-FILES-VERIFY.json').read_text()):
 assert digest(dest/x['path'])==x['afterSha256'];q=OUT/'final-files'/x['path'];q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(dest/x['path'],q)
save('BASELINE-CHAIN.json',rows)
print('seven stages check/apply and manifest/asset reads; seven final file hashes exact')
