from pathlib import Path
import datetime, hashlib, json, subprocess, time
w=Path(r"C:/Users/12648/AppData/Local/Temp/pipocket-schema-nine-fix-3krrxj6c/asset-install-vocabulary")
lead=Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/schema-nine-fix")
out=lead/'asset-install'
source=Path(r"F:/workspace/pi-mobile/pipocket/app/lib/engine_asset_transaction.dart")
config=Path(r"F:/workspace/pi-mobile/pipocket/app/.dart_tool/package_config.json")
pi13=Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz")
pi14=lead/'candidate/app/assets/engine/pi.tgz'
npm=Path(r"F:/workspace/pi-mobile/pipocket/app/assets/engine/npm.tgz")
provenance=lead/'provenance.json'
verification=lead/'asset-verification.json'
def h(p): return hashlib.sha256(p.read_bytes()).hexdigest()
inputs={str(p):{'bytes':p.stat().st_size,'sha256':h(p)} for p in [source,config,pi13,pi14,npm,provenance,verification,w/'asset-install-probe.dart']}
assert inputs[str(pi13)]['sha256']=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
asset=json.loads(verification.read_text())
assert h(pi14)==asset['sha256']==asset['secondReadSha256']
(out/'INPUTS.json').write_text(json.dumps(inputs,indent=2)+'\n',encoding='utf-8')
command=[r"F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe",'--packages='+str(config),str(w/'asset-install-probe.dart')]
start=datetime.datetime.now(datetime.timezone.utc).isoformat()
t=time.monotonic()
r=subprocess.run(command,capture_output=True)
(out/'dart-install.stdout').write_bytes(r.stdout)
(out/'dart-install.stderr').write_bytes(r.stderr)
record={'command':command,'cwd':str(Path.cwd()),'startedUtc':start,'elapsedSeconds':time.monotonic()-t,'exitCode':r.returncode}
(out/'COMMAND.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
print(json.dumps(record,indent=2),flush=True)
print(r.stdout.decode('utf-8',errors='replace'),flush=True)
print(r.stderr.decode('utf-8',errors='replace'),flush=True)
if r.returncode!=0: raise SystemExit(r.returncode)
(out/'DART-INSTALL.json').write_bytes((w/'dart-install-result.json').read_bytes())
support=w/'support'
installed=support/'pi-apk'
engine=w.parent/'engine-final/pi-apk'
prov=json.loads(provenance.read_text())
prefix='node_modules/@earendil-works/pi-schema/'
rows=[]
for rel, expected in prov['runtimeJs'].items():
 p=installed/prefix/rel
 runtime=engine/prefix/rel
 actual=h(p)
 assert actual==expected==h(runtime),(rel,actual,expected,h(runtime))
 assert actual==asset['files']['pi-apk/'+prefix+rel],rel
 rows.append({'path':prefix+rel,'sha256':actual,'runtimeMatch':True,'provenanceMatch':True,'archiveVerificationMatch':True})
sidecar=installed/prefix/'pipocket-patch.json'
assert h(sidecar)==h(engine/prefix/'pipocket-patch.json')==asset['files']['pi-apk/'+prefix+'pipocket-patch.json']
assert json.loads(sidecar.read_text())==prov
canary={p.relative_to(support).as_posix():{'bytes':p.stat().st_size,'sha256':h(p)} for p in sorted((support/'pi-home').rglob('*')) if p.is_file()}
unchanged={path:h(Path(path))==detail['sha256'] for path,detail in inputs.items()}
assert all(unchanged.values()),unchanged
result={'scope':'real Dart archive installation on Windows; no Android/device verification','inputFilesUnchanged':unchanged,'runtimeFilesVerified':len(rows),'runtimeFiles':rows,'sidecar':{'path':str(sidecar),'sha256':h(sidecar),'runtimeAndArchiveAndProvenanceMatch':True},'syntheticCanariesAfterBothInstalls':canary,'support':str(support),'sourceSha256':h(source),'packageConfigSha256':h(config)}
(out/'INSTALLED-VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'runtimeFilesVerified':len(rows),'allInputsUnchanged':all(unchanged.values()),'sidecarVerified':True,'canaries':len(canary)},indent=2),flush=True)
