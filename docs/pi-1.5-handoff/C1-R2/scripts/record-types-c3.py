from run import *
# Preserve exact type-check sources and record the expected negative diagnostic.
(OUT/'types').mkdir(exist_ok=True)
for p in (ROOT/'types').glob('*'):
 if p.is_file():shutil.copyfile(p,OUT/'types'/p.name)
negative=(OUT/'logs/types-sdk-negative.stdout').read_text(encoding='utf-8-sig');assert negative.count('TS2305')==3
save('types/RESULT.json',{'compiler':'7.0.2','hostStaticAndTSchemaExit':0,'schemaAndAgentToolParamsExit':0,'directSdkNamedTypeExpectedExit':1,'expectedMissingExports':['Type','Static','TSchema'],'diagnosticCount':negative.count('TS2305'),'strict':True,'skipLibCheckScope':'Third-party declaration internals only; strict equality and negative samples verify consumed inferred types are not any','sdkRuntimeNotExecuted':True})
# Compare and check C3 in a separate minimal copy; do not overlay its files into the selected baseline.
patch=SHARED/'docs/pi-1.5-handoff/C3-R2/status-tests.patch';folder=ROOT/'c3-compat';files=['app/lib/async_runs.dart','app/test/logic/async_runs_084_test.dart']
for rel in files:
 p=folder/rel;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/'baseline'/rel,p)
for action in ['check','apply']:
 r=run('c3-independent-'+action,['git','-c','core.autocrlf=true','apply']+(['--check'] if action=='check' else [])+[str(patch)],folder);assert r['exitCode']==0
save('C3-COMBINATION.json',{'selectedBaseline':'shared+W3+W4v2+lead-stable+C1-v1+leader-replay-guard','C3AppliedToSelectedBaseline':False,'independentPatch':{'path':str(patch),'sha256':digest(patch),'files':files,'overlapWithC1ProductOrSettingsTests':[]},'independentOutputHashes':{r:digest(folder/r) for r in files}})
