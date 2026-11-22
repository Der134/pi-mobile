from run import *
p=SHARED/'docs/pi-1.5-handoff/lead/C1-review/replay-input-guard.patch';original=SHARED/'docs/pi-1.5-handoff/C1/files/app/test/logic/c1_stream_replay.dart';current=ROOT/'baseline/app/test/logic/c1_stream_replay.dart';assert digest(original)==digest(current)
for mode in ['check','apply']:
 r=run('leader-guard-crlf-'+mode,['git','-c','core.autocrlf=true','apply']+(['--check'] if mode=='check' else [])+[str(p)],ROOT/'baseline');assert r['exitCode']==0
save('BASELINE.json',{'version':'C1-R2-base','manifest':json.loads((ROOT/'baseline/app/assets/engine/engine_manifest.json').read_text()),'assetSha256':digest(ROOT/'baseline/app/assets/engine/pi.tgz'),'guardSha256':digest(p),'c1ProductPatchSha256':digest(SHARED/'docs/pi-1.5-handoff/C1/patches/C1-v1-stable-partial-tool-results.patch'),'C3PatchApplied':False})
