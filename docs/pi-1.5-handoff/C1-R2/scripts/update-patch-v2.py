from run import *
patchdir=OUT/'patches';history=OUT/'patches-history';history.mkdir();shutil.copyfile(patchdir/'C1-R2-tests.patch',history/'C1-R2-tests-before-analyze-fix.patch');shutil.copyfile(OUT/'PATCHES.json',history/'PATCHES-before-analyze-fix.json')
repo=ROOT/'patch-build';rel='app/test/host/settings_manager_host.dart';shutil.copyfile(ROOT/'baseline'/rel,repo/rel)
new=['app/test/logic/multi_tool_frames_test.dart','app/test/host/settings_manager_host.dart']+[p.relative_to(ROOT/'baseline').as_posix() for p in (ROOT/'baseline/app/test/logic/fixtures/c1r2-multi').iterdir()]
r=run('make-C1-R2-tests-v2',['git','-c','core.autocrlf=true','diff','--binary','--no-ext-diff','--',*new],repo);assert r['exitCode']==0;shutil.copyfile(OUT/'logs/make-C1-R2-tests-v2.stdout',patchdir/'C1-R2-tests.patch')
base=ROOT/'patch-check-v2';p=base/'app/lib/chat_reducer.dart';p.parent.mkdir(parents=True);shutil.copyfile(OUT/'chat_reducer.r2-base.dart',p)
for name in ['app/lib/async_runs.dart','app/test/logic/async_runs_084_test.dart']:
 target=base/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/'c3-compat'/name,target)
for name in ['C1-R2-chat-reducer.patch','C1-R2-tests.patch']:
 for action in ['check','apply']:
  args=['git','-c','core.autocrlf=true','apply']+(['--check'] if action=='check' else [])+[str(patchdir/name)]
  r=run('final-patch-v2-'+name+'-'+action,args,base);assert r['exitCode']==0
for rel in ['app/lib/chat_reducer.dart',*new]:
 assert digest(base/rel)==digest(ROOT/'baseline'/rel)
 target=OUT/'files'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/'baseline'/rel,target)
save('CHANGED-FILES.json',[{'path':rel,'role':'product' if rel=='app/lib/chat_reducer.dart' else 'test','beforeSha256':digest(OUT/'chat_reducer.r2-base.dart') if rel=='app/lib/chat_reducer.dart' else None,'afterSha256':digest(ROOT/'baseline'/rel)} for rel in ['app/lib/chat_reducer.dart',*new]])
save('PATCHES.json',[{'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(patchdir.iterdir())])
print(json.dumps(json.loads((OUT/'PATCHES.json').read_text())))
