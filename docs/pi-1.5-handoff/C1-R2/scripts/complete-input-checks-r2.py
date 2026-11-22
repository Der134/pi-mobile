from run import *
# Final expanded dependency inventory includes build/ directories: they contain executable TypeBox code.
for label,base in [('engine150',ROOT/'engine150'),('fixed-npm',ROOT/'runtime/agent/npm'),('type-deps',ROOT/'types/node_modules')]:
 records=[{'path':p.relative_to(base).as_posix(),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(base.rglob('*')) if p.is_file()]
 save('COMPLETE-'+label+'.json',records)
# Verify lead manifest without reading any auth.json.
base=SHARED/'docs/pi-1.5-handoff/lead/W4-followup';manifest=json.loads((base/'SHA256.json').read_text(encoding='utf-8-sig'));checks=[]
for row in manifest:
 p=base/row['path'];assert p.name.lower()!='auth.json','auth entry is not authorized input'
 actual=digest(p);checks.append({**row,'actualSha256':actual,'match':actual.lower()==row['sha256'].lower()})
save('FOLLOWUP-MANIFEST-VERIFIED.json',checks);assert all(x['match'] for x in checks)
initial=json.loads((OUT/'INPUTS.json').read_text());drifts=[]
for row in initial:
 p=SHARED/row['path'];assert p.name.lower()!='auth.json'
 actual=digest(p) if p.exists() else None
 if actual!=row['sha256'] or p.stat().st_size!=row['bytes']:drifts.append({'path':row['path'],'before':row,'afterSha256':actual,'afterBytes':p.stat().st_size if p.exists() else None})
save('INPUT-DRIFT.json',drifts)
snapshot('end')
print(json.dumps({'leadManifest':len(checks),'inputDrifts':len(drifts)}))
