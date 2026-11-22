import hashlib, json, os, pathlib, shutil, tarfile
ROOT=pathlib.Path(r'F:\workspace\pi-mobile')
OUT=pathlib.Path(os.environ.get('C2_OUTPUT',str(ROOT/'docs/pi-1.5-handoff/C2')))
W=pathlib.Path(json.loads((OUT/'work-location.json').read_text())['work'])
src=pathlib.Path(r'C:\Users\12648\.pi\agent\npm')
agent=W/'agent'; agent.mkdir()
for name in ['home','cwd','tmp','repro','logs','engine']:(W/name).mkdir()
def ignore(path,names): return [n for n in names if n.lower()=='auth.json']
shutil.copytree(src, agent/'npm', ignore=ignore)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
files=[]
for p in (agent/'npm').rglob('*'):
 if p.is_file():
  rel=p.relative_to(agent/'npm'); original=src/rel
  h=digest(p); original_h=digest(original)
  if h!=original_h: raise RuntimeError('copy mismatch '+str(rel))
  files.append({'path':str(rel).replace('\\','/'),'bytes':p.stat().st_size,'sha256':h})
(OUT/'logs/npm-inputs.json').write_text(json.dumps(files,indent=2),encoding='utf-8')
pkg=json.loads((agent/'npm/node_modules/pi-lens/package.json').read_text(encoding='utf-8'))
if pkg['version']!='4.4.8': raise RuntimeError('lens version drift')
with tarfile.open(W/'pipocket/app/assets/engine/pi.tgz','r:gz') as tf: tf.extractall(W/'engine',filter='data')
(agent/'extensions').mkdir()
repro=ROOT/'docs/pi-1.5-handoff/W4/packages/evidence/repro'
for name in ['w4-rpc.mjs','w1-faux.ts','p4b-lens.mjs','p4c-lens.mjs','p4d-lens.mjs']:
 shutil.copyfile(repro/name,W/'repro'/name)
shutil.copyfile(repro/'w1-faux.ts',agent/'extensions/probe-faux.ts')
(agent/'settings.json').write_text(json.dumps({'packages':['npm:pi-lens']}),encoding='utf-8')
shutil.copyfile(ROOT/'docs/pi-1.5-handoff/W4/packages/evidence/workspace/sample.ts',W/'cwd/sample.ts')
print(json.dumps({'work':str(W),'npm_files':len(files),'npm_bytes':sum(x['bytes'] for x in files),'pi_cli':str(W/'engine/pi-apk/dist/cli.js')}))
