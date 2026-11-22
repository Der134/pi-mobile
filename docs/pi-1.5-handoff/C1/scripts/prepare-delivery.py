from run import *
import difflib,gzip
(OUT/'patches').mkdir(exist_ok=True);(OUT/'files/app/lib').mkdir(parents=True,exist_ok=True);(OUT/'files/app/test/logic').mkdir(parents=True,exist_ok=True)
changes=[];diff=''
for rel,before in [('app/lib/chat_reducer.dart',OUT/'chat_reducer.before.dart'),('app/test/logic/c1_stream_replay.dart',None)]:
 p=ROOT/'baseline'/rel;q=OUT/'files'/rel;shutil.copyfile(p,q);old=before.read_bytes().decode('utf-8').splitlines(keepends=True) if before else []
 diff+='diff --git a/'+rel+' b/'+rel+'\n'+('new file mode 100644\n' if not before else '');diff+=''.join(difflib.unified_diff(old,p.read_bytes().decode('utf-8').splitlines(keepends=True),fromfile='a/'+rel if before else '/dev/null',tofile='b/'+rel))
 changes.append({'path':rel,'beforeSha256':digest(before) if before else None,'afterSha256':digest(p)})
patch=OUT/'patches/C1-v1-stable-partial-tool-results.patch';patch.write_text(diff,encoding='utf-8',newline='\n');save('CHANGED-FILES.json',changes)
check=ROOT/'patch-check';(check/'app/lib').mkdir(parents=True,exist_ok=True);shutil.copyfile(OUT/'chat_reducer.before.dart',check/'app/lib/chat_reducer.dart')
for action in ['check','apply']:
 r=run('c1-patch-verified-'+action,['git','-c','core.autocrlf=false','apply']+(['--check'] if action=='check' else [])+[str(patch)],check);assert r['exitCode']==0
save('patch-application.json',[{'path':x['path'],'sha256':digest(check/x['path']),'expected':x['afterSha256'],'match':digest(check/x['path'])==x['afterSha256']} for x in changes])
archive=OUT/'fixtures/w1-fixed-npm.tar.gz';archive.parent.mkdir(exist_ok=True);source=ROOT/'runtime/agent/npm';expected={r['path']:r['sha256'] for r in json.loads((OUT/'w1-dependencies.json').read_text())}
with tarfile.open(archive,'w:gz',compresslevel=6) as t:
 for rel,sha in expected.items():
  p=source/rel;assert p.name.lower()!='auth.json' and digest(p)==sha;t.add(p,arcname=rel,recursive=False)
with tarfile.open(archive) as t:
 for m in t.getmembers():assert hashlib.sha256(t.extractfile(m).read()).hexdigest()==expected[m.name]
save('fixtures/w1-fixed-npm.verification.json',{'files':len(expected),'sha256':digest(archive),'bytes':archive.stat().st_size,'allMembersMatch':True,'excludes':'auth.json'})
repro=OUT/'scripts';repro.mkdir(exist_ok=True)
for p in ROOT.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs','.ts']:shutil.copyfile(p,repro/p.name)
# Fixed faux extension needed by independently spawned processes.
shutil.copyfile(ROOT/'runtime/agent/extensions/probe-faux.ts',OUT/'fixtures/probe-faux.ts')
for p in (ROOT/'runtime/f-install/npm-cache/_logs').glob('*'):
 if p.is_file():q=OUT/'f/npm-logs'/p.name;q.parent.mkdir(exist_ok=True);shutil.copyfile(p,q)
# Retain exact modified reducer versions used in failed and successful runs.
save('VERSIONS.json',{'deliveryVersion':'C1-v1','upstreamCommit':'f9a26365568127461c47a07a37dcb42c140a3ac5','baselineManifest':json.loads((ROOT/'baseline/app/assets/engine/engine_manifest.json').read_text()),'pi150Sha256':digest(ROOT/'baseline/app/assets/engine/pi.tgz'),'pi130Sha256':digest(SHARED/'pipocket/app/assets/engine/pi.tgz'),'patchSha256':digest(patch),'enginePackages':[{v:json.loads((ROOT/f'engine{v}/pi-apk/package.json').read_text())['version']} for v in ['130','150']]})
print('patch',digest(patch),'npm archive',archive.stat().st_size)
