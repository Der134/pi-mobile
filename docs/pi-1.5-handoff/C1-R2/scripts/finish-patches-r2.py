from run import *
patchdir=OUT/'patches';check=ROOT/'patch-check'
new=['app/test/logic/multi_tool_frames_test.dart','app/test/host/settings_manager_host.dart']+[p.relative_to(ROOT/'baseline').as_posix() for p in (ROOT/'baseline/app/test/logic/fixtures/c1r2-multi').iterdir()]
base=ROOT/'c3-compat';p=base/'app/lib/chat_reducer.dart';assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(OUT/'chat_reducer.r2-base.dart',p)
for name in ['C1-R2-chat-reducer.patch','C1-R2-tests.patch']:
 for action in ['check','apply']:
  args=['git','-c','core.autocrlf=true','apply']+(['--check'] if action=='check' else [])+[str(patchdir/name)]
  r=run('c3-combination-v2-'+name+'-'+action,args,base);assert r['exitCode']==0
for rel in ['app/lib/chat_reducer.dart',*new]:assert digest(check/rel)==digest(ROOT/'baseline'/rel),rel
save('CHANGED-FILES.json',[{'path':rel,'role':'product' if rel=='app/lib/chat_reducer.dart' else 'test','beforeSha256':digest(OUT/'chat_reducer.r2-base.dart') if rel=='app/lib/chat_reducer.dart' else None,'afterSha256':digest(ROOT/'baseline'/rel)} for rel in ['app/lib/chat_reducer.dart',*new]])
for rel in ['app/lib/chat_reducer.dart',*new]:
 p=OUT/'files'/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/'baseline'/rel,p)
save('PATCHES.json',[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(patchdir.iterdir())])
print('patches byte-verified',len(new)+1)
