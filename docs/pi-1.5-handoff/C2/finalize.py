import hashlib,json,os,pathlib,shutil,subprocess
ROOT=pathlib.Path(r'F:\workspace\pi-mobile'); OUT=ROOT/'docs/pi-1.5-handoff/C2'; LOG=OUT/'logs'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
extra=['docs/pi-1.5-handoff/lead/W4-fix-dispatch-2026-11-05.md',
 'docs/pi-1.5-handoff/W1/evidence/ENVIRONMENT.json','docs/pi-1.5-handoff/W4/packages/INPUTS.json',
 'docs/pi-1.5-handoff/W4/packages/W4-PACKAGES.md','docs/pi-1.5-handoff/W4/android/W4-E3.md',
 'docs/pi-1.5-handoff/W4/packages/evidence/workspace/sample.ts']
extra += ['docs/pi-1.5-handoff/W4/packages/evidence/repro/'+n for n in ['p4b-lens.mjs','p4c-lens.mjs','p4d-lens.mjs','w4-rpc.mjs','w1-faux.ts']]
extra += ['C:/Users/12648/.pi/agent/npm/'+n for n in ['package.json','package-lock.json','node_modules/pi-lens/package.json','node_modules/pi-lens/dist/index.js','node_modules/pi-lens/README.md','node_modules/pi-lens/docs/release-qa-baseline.md','node_modules/@ast-grep/cli/package.json','node_modules/@ast-grep/napi/package.json','node_modules/web-tree-sitter/package.json','node_modules/web-tree-sitter/tree-sitter.wasm','node_modules/pi-lens/grammars/tree-sitter-typescript.wasm','node_modules/pi-lens/grammars/tree-sitter-typescript.wasm.json']]
result=[]
for x in extra:
 p=pathlib.Path(x) if ':/' in x else ROOT/x
 result.append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)})
(OUT/'INPUTS_EXTRA.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
old=json.loads((OUT/'INPUTS.json').read_text(encoding='utf-8'))
recheck=[]
for name,entry in old.items():
 p=ROOT/name; actual=sha(p) if p.is_file() else None
 recheck.append({'path':name,'start':entry['sha256'],'end':actual,'same':actual==entry['sha256']})
(LOG/'input-recheck.json').write_text(json.dumps(recheck,indent=2),encoding='utf-8')
cmds=[]
for name,cwd,args in [('root-status-final',ROOT,['git','status','--porcelain=v1']),('app-status-final',ROOT/'pipocket',['git','status','--porcelain=v1']),('root-head-final',ROOT,['git','rev-parse','HEAD']),('app-head-final',ROOT/'pipocket',['git','rev-parse','HEAD'])]:
 p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (LOG/(name+'.stdout')).write_bytes(p.stdout); (LOG/(name+'.stderr')).write_bytes(p.stderr)
 cmds.append({'name':name,'cwd':str(cwd),'argv':args,'exit':p.returncode})
(LOG/'final-commands.json').write_text(json.dumps(cmds,indent=2),encoding='utf-8')
# Remove only this worker's known disposable directories after required evidence exists.
required=['logs/host-run/lens-raw.json','logs/host-run2/lens-raw.json','logs/npm-inputs.json','logs/tracked-inputs.json','test-fixture.patch','REPORT.md']
if not all((OUT/x).is_file() for x in required): raise RuntimeError('evidence incomplete; do not delete')
w=pathlib.Path(json.loads((OUT/'work-location.json').read_text(encoding='utf-8'))['work']).resolve()
base=pathlib.Path(r'C:\Users\12648\AppData\Local\Temp').resolve()
if w.parent!=base or not w.name.startswith('pipocket-c2-'): raise RuntimeError('unsafe temp cleanup target')
archive_checks=[]
for run in ['host-run','host-run2']:
 for name in ['lens-raw.json','probe-input.json','probe-result.json']:
  src=w/run/'logs'/name; dst=OUT/'logs'/run/name
  archive_checks.append({'source':str(src),'destination':str(dst),'sha256':sha(src),'match':sha(src)==sha(dst)})
 for source,dest in [('repro/lens-probe.mjs','source/lens-probe.mjs'),('repro/w4-rpc.mjs','source/w4-rpc.mjs'),('agent/extensions/probe-faux.ts','source/probe-faux.ts')]:
  src=w/run/source; dst=OUT/'logs'/run/dest
  archive_checks.append({'source':str(src),'destination':str(dst),'sha256':sha(src),'match':sha(src)==sha(dst)})
(LOG/'archive-checks.json').write_text(json.dumps(archive_checks,indent=2),encoding='utf-8')
if not all(x['match'] for x in archive_checks): raise RuntimeError('archive mismatch; do not delete')
cleanup={'checked_target':str(w),'required_evidence':required,'archive_checks':len(archive_checks),'removed':False,'error':None}
try:
 shutil.rmtree(w); cleanup['removed']=not w.exists()
except Exception as e: cleanup['error']=repr(e)
probe=(base/'pipocket-c2-probe').resolve()
if probe.parent==base and probe.name=='pipocket-c2-probe' and probe.exists():
 try: shutil.rmtree(probe);cleanup['probe_removed']=not probe.exists()
 except Exception as e: cleanup['probe_error']=repr(e)
(LOG/'cleanup.json').write_text(json.dumps(cleanup,indent=2),encoding='utf-8')
cache=OUT/'__pycache__'
if cache.is_dir():shutil.rmtree(cache)
items=[]
for p in sorted(OUT.rglob('*')):
 if p.is_file() and p.name!='SHA256.json': items.append({'path':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
(OUT/'SHA256.json').write_text(json.dumps(items,indent=2),encoding='utf-8')
print(json.dumps({'files':len(items),'cleanup':cleanup,'changed_inputs':[x for x in recheck if not x['same']]}))
