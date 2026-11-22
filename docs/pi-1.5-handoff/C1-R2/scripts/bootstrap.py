import os,sys,json,hashlib,shutil,tarfile,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent; packet=Path(sys.argv[1]).resolve(); shared=Path(sys.argv[2]).resolve()
assert str(root).lower().startswith(str(Path(os.environ['TEMP']).resolve()).lower()+os.sep.lower()),'Reproduction must be in a fresh system temp directory'
assert not (root/'baseline').exists(),'Refuse to overwrite an existing reproduction'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
inputs={r['path']:r['sha256'] for r in json.loads((packet/'INPUTS.json').read_text(encoding='utf-8-sig'))}
tracked=json.loads((packet/'tracked-source.json').read_text(encoding='utf-8-sig'))
logs=root/'delivery/logs';logs.mkdir(parents=True,exist_ok=True)
def command(name,args,cwd):
 r=subprocess.run(args,cwd=cwd,capture_output=True);(logs/(name+'.stdout')).write_bytes(r.stdout);(logs/(name+'.stderr')).write_bytes(r.stderr);(logs/(name+'.json')).write_text(json.dumps({'command':list(map(str,args)),'cwd':str(cwd),'exitCode':r.returncode},indent=2),encoding='utf-8');assert r.returncode==0,name
command('shared-head',['git','rev-parse','HEAD'],shared/'pipocket');assert (logs/'shared-head.stdout').read_text().strip()=='7182ed947b97aba909dd39858d0ac0455b53262f'
for r in tracked:
 p=shared/'pipocket'/r['path'];assert p.name.lower()!='auth.json';assert sha(p)==r['sha256'],r['path'];q=root/'baseline'/r['path'];q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
steps=[('W3/W3-text.patch',False),('W4/patches/app-proto/app-proto.patch',True),('lead/W4-followup/stable-fixes.patch',True)]
for i,(rel,crlf) in enumerate(steps):
 p=shared/'docs/pi-1.5-handoff'/rel;assert sha(p)==inputs[p.relative_to(shared).as_posix()]
 for mode in ['check','apply']:command('baseline-'+str(i)+'-'+mode,['git','-c','core.autocrlf='+str(crlf).lower(),'apply']+(['--check'] if mode=='check' else [])+[str(p)],root/'baseline')
 if i==0:
  candidate=shared/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz';assert sha(candidate)=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c';shutil.copyfile(candidate,root/'baseline/app/assets/engine/pi.tgz')
 manifest=json.loads((root/'baseline/app/assets/engine/engine_manifest.json').read_text(encoding='utf-8-sig'));assert manifest=={'assetVersion':13,'piVersion':'1.5.0'};assert sha(root/'baseline/app/assets/engine/pi.tgz')=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
p=packet/'patches/C1-v1-stable-partial-tool-results.patch';versions=json.loads((packet/'VERSIONS.json').read_text());assert sha(p)==versions['patchSha256']
for mode in ['check','apply']:command('C1-'+mode,['git','-c','core.autocrlf=false','apply']+(['--check'] if mode=='check' else [])+[str(p)],root/'baseline')
for r in json.loads((packet/'CHANGED-FILES.json').read_text()):assert sha(root/'baseline'/r['path'])==r['afterSha256']
for v,archive in [('150',root/'baseline/app/assets/engine/pi.tgz'),('130',shared/'pipocket/app/assets/engine/pi.tgz')]:
 assert sha(archive)==versions['pi'+v+'Sha256'];dest=root/('engine'+v);dest.mkdir()
 with tarfile.open(archive) as t:t.extractall(dest,filter='data')
for sub in ['agent/extensions','home','cwd','tmp']:(root/'runtime'/sub).mkdir(parents=True,exist_ok=True)
archive=packet/'fixtures/w1-fixed-npm.tar.gz';info=json.loads((packet/'fixtures/w1-fixed-npm.verification.json').read_text());assert sha(archive)==info['sha256']
with tarfile.open(archive) as t:
 assert all(Path(m.name).name.lower()!='auth.json' for m in t.getmembers());t.extractall(root/'runtime/agent/npm',filter='data')
for r in json.loads((packet/'w1-dependencies.json').read_text()):assert sha(root/'runtime/agent/npm'/r['path'])==r['sha256']
shutil.copyfile(packet/'fixtures/probe-faux.ts',root/'runtime/agent/extensions/probe-faux.ts')
shutil.copytree(packet/'images',root/'delivery/images')
config=shared/'pipocket/app/.dart_tool/package_config.json';record=json.loads((packet/'dart-package-config-input.json').read_text());assert sha(config)==record['sha256'];(root/'baseline/app/.dart_tool').mkdir();shutil.copyfile(config,root/'baseline/app/.dart_tool/package_config.json')
print(json.dumps({'root':str(root),'status':'initialized','baselineManifest':manifest,'node':shutil.which('node'),'noUserAuthAccess':True},indent=2))
