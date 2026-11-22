from run import *
patchdir=OUT/'patches';patchdir.mkdir(exist_ok=True)
repo=ROOT/'patch-build';repo.mkdir(exist_ok=True)
r=run('patch-git-init',['git','init'],repo);assert r['exitCode']==0
p=repo/'app/lib/chat_reducer.dart';p.parent.mkdir(parents=True);shutil.copyfile(OUT/'chat_reducer.r2-base.dart',p)
r=run('patch-stage-before',['git','-c','core.autocrlf=true','add','app/lib/chat_reducer.dart'],repo);assert r['exitCode']==0
shutil.copyfile(ROOT/'baseline/app/lib/chat_reducer.dart',p)
new=['app/test/logic/multi_tool_frames_test.dart','app/test/host/settings_manager_host.dart']+[p.relative_to(ROOT/'baseline').as_posix() for p in (ROOT/'baseline/app/test/logic/fixtures/c1r2-multi').iterdir()]
for rel in new:
 p=repo/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/'baseline'/rel,p)
r=run('patch-intent-tests',['git','add','-N',*new],repo);assert r['exitCode']==0
for name,paths in [('C1-R2-chat-reducer.patch',['app/lib/chat_reducer.dart']),('C1-R2-tests.patch',new)]:
 r=run('make-'+name,['git','-c','core.autocrlf=true','diff','--binary','--no-ext-diff','--',*paths],repo);assert r['exitCode']==0
 shutil.copyfile(OUT/'logs'/('make-'+name+'.stdout'),patchdir/name)
shutil.copyfile(SHARED/'docs/pi-1.5-handoff/C1/patches/C1-v1-stable-partial-tool-results.patch',patchdir/'C1-v1-stable-partial-tool-results.patch')
shutil.copyfile(SHARED/'docs/pi-1.5-handoff/lead/C1-review/replay-input-guard.patch',patchdir/'replay-input-guard.patch')
check=ROOT/'patch-check';check.mkdir();p=check/'app/lib/chat_reducer.dart';p.parent.mkdir(parents=True);shutil.copyfile(OUT/'chat_reducer.r2-base.dart',p)
for base,label in [(check,'clean-c1-v1'),(ROOT/'c3-compat','c3-combination')]:
 for name in ['C1-R2-chat-reducer.patch','C1-R2-tests.patch']:
  for action in ['check','apply']:
   args=['git','-c','core.autocrlf=true','apply']+(['--check'] if action=='check' else [])+[str(patchdir/name)]
   r=run(label+'-'+name+'-'+action,args,base);assert r['exitCode']==0
for rel in ['app/lib/chat_reducer.dart',*new]:assert digest(check/rel)==digest(ROOT/'baseline'/rel),rel
save('CHANGED-FILES.json',[{'path':rel,'role':'product' if rel=='app/lib/chat_reducer.dart' else 'test','beforeSha256':digest(OUT/'chat_reducer.r2-base.dart') if rel=='app/lib/chat_reducer.dart' else None,'afterSha256':digest(ROOT/'baseline'/rel)} for rel in ['app/lib/chat_reducer.dart',*new]])
for rel in ['app/lib/chat_reducer.dart',*new]:
 p=OUT/'files'/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/'baseline'/rel,p)
save('PATCHES.json',[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(patchdir.iterdir())])
print('patches byte-verified',len(new)+1)
