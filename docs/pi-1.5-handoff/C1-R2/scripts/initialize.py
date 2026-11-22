from run import *
# Full current input bytes, including the leader-edited C1 manifest, are frozen before work.
snapshot('start')
packet=SHARED/'docs/pi-1.5-handoff/C1';checks=[]
for row in json.loads((packet/'SHA256.json').read_text(encoding='utf-8-sig')):
 p=packet/row['path'];a=digest(p);checks.append({**row,'actualSha256':a,'actualBytes':p.stat().st_size,'match':a==row['sha256'] and p.stat().st_size==row['bytes']})
save('C1-input-check.json',checks);assert all(x['match'] for x in checks)
assert digest(packet/'patches/C1-v1-stable-partial-tool-results.patch')=='e8bacb4737f27c4c831cf5f5a8361dda6a90ccf95fc0f38cb0f29c2c49c8cfe1'
paths=[SHARED/n for n in ['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md']]
for folder in ['W0-F','W3','W4','C1','C3-R2','lead/C1-review','lead/W4-followup','lead/W4-prompts-2026-11-05']:
 paths.extend(p for p in (SHARED/'docs/pi-1.5-handoff'/folder).rglob('*') if p.is_file() and p.name.lower()!='auth.json')
save('INPUTS.json',[{'path':p.relative_to(SHARED).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(set(paths))])
# Copies of the requested prose and row matrix, so later source drift is comparable.
for p in paths:
 if p.name in ['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','REVIEW.md','REPORT.md','COVERAGE.md','COVERAGE-ROWS.json','OPEN-ITEMS.md','REPRO.md','C3-INTERFACE.md','C1.md'] or p.parent.name=='W0-F' and p.suffix=='.md':
  q=OUT/'inputs'/p.relative_to(SHARED);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
print('C1 verified',len(checks))
r=run('bootstrap',[sys.executable,'-X','utf8',str(ROOT/'bootstrap.py'),str(packet),str(SHARED)],ROOT,timeout=900);print(r);assert r['exitCode']==0
p=SHARED/'docs/pi-1.5-handoff/lead/C1-review/replay-input-guard.patch'
for mode in ['check','apply']:
 r=run('leader-guard-'+mode,['git','-c','core.autocrlf=false','apply']+(['--check'] if mode=='check' else [])+[str(p)],ROOT/'baseline');assert r['exitCode']==0
save('BASELINE.json',{'version':'C1-R2-base','manifest':json.loads((ROOT/'baseline/app/assets/engine/engine_manifest.json').read_text()),'assetSha256':digest(ROOT/'baseline/app/assets/engine/pi.tgz'),'guardSha256':digest(p),'c1ProductPatchSha256':digest(packet/'patches/C1-v1-stable-partial-tool-results.patch'),'C3PatchApplied':False})
