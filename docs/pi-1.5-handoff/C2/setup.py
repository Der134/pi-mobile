import hashlib, json, os, pathlib, shutil, subprocess, tempfile

ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
OUT = pathlib.Path(os.environ.get('C2_OUTPUT', str(ROOT / 'docs/pi-1.5-handoff/C2')))
LOG = OUT / 'logs'
LOG.mkdir(parents=True, exist_ok=False)
WORK = pathlib.Path(tempfile.mkdtemp(prefix='pipocket-c2-', dir=r'C:\Users\12648\AppData\Local\Temp'))
(OUT / 'work-location.json').write_text(json.dumps({'work': str(WORK)}, indent=2), encoding='utf-8')
records = []
def run(name, args, cwd, check=True):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    (LOG / (name + '.stdout')).write_bytes(p.stdout)
    (LOG / (name + '.stderr')).write_bytes(p.stderr)
    records.append({'name':name, 'cwd':str(cwd), 'argv':list(map(str,args)), 'exit':p.returncode})
    (LOG / 'commands.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
    if check and p.returncode:
        raise RuntimeError(f'{name}: exit {p.returncode}')
    return p.stdout
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()
inputs = ['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-dispatch-v3-2026-11-04.md',
 'docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md', 'docs/pi-1.5-handoff/W1/W1-EXTENSIONS.md',
 'docs/pi-1.5-handoff/W3/W3-ENGINE.md','docs/pi-1.5-handoff/W3/W3-text.patch',
 'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz','docs/pi-1.5-handoff/W4/README.md',
 'docs/pi-1.5-handoff/W4-review/REVIEW.md','docs/pi-1.5-handoff/lead/W4-acceptance.md',
 'docs/pi-1.5-handoff/lead/W4-followup/REVIEW.md','docs/pi-1.5-handoff/lead/W4-followup/SHA256.json',
 'docs/pi-1.5-handoff/lead/W4-followup/stable-fixes.patch',
 'docs/pi-1.5-handoff/W4/patches/app-proto/app-proto.patch']
binding={x:{'sha256':sha(ROOT/x),'bytes':(ROOT/x).stat().st_size} for x in inputs}
(OUT/'INPUTS.json').write_text(json.dumps(binding,indent=2),encoding='utf-8')
assert binding[inputs[-1]]['sha256']=='ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282'
assert binding[inputs[9]]['sha256']=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
follow=ROOT/'docs/pi-1.5-handoff/lead/W4-followup'
checks=[]
for entry in json.loads((follow/'SHA256.json').read_text(encoding='utf-8-sig')):
    p=follow/entry['path']
    got=sha(p) if p.is_file() else None
    checks.append({'path':entry['path'],'expected':entry['sha256'],'actual':got,'match':got==entry['sha256']})
(LOG/'followup-hashes.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
if not all(c['match'] for c in checks): raise RuntimeError('W4 followup hash mismatch; compare before proceeding')
run('root-head',['git','rev-parse','HEAD'],ROOT)
run('root-status',['git','status','--porcelain=v1'],ROOT)
head=run('app-head',['git','rev-parse','HEAD'],ROOT/'pipocket').decode().strip()
run('app-status',['git','status','--porcelain=v1'],ROOT/'pipocket')
if head!='7182ed947b97aba909dd39858d0ac0455b53262f': raise RuntimeError('App HEAD drift; comparison required')
files=run('tracked-files',['git','ls-files','-z'],ROOT/'pipocket').decode('utf-8').split('\0')
app=WORK/'pipocket'; app.mkdir()
tracked=[]
for name in filter(None, files):
    if pathlib.PurePosixPath(name).name.lower()=='auth.json': raise RuntimeError('refuse auth.json')
    src=ROOT/'pipocket'/name
    if not src.is_file(): raise RuntimeError('tracked file missing '+name)
    dst=app/name; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dst)
    tracked.append({'path':name,'sha256':sha(src),'bytes':src.stat().st_size})
(LOG/'tracked-inputs.json').write_text(json.dumps(tracked,indent=2),encoding='utf-8')
def snapshot(name):
    m=app/'app/assets/engine/engine_manifest.json'; a=app/'app/assets/engine/pi.tgz'
    x={'manifest':json.loads(m.read_text(encoding='utf-8-sig')),'manifest_sha256':sha(m),'pi_tgz_sha256':sha(a)}
    (LOG/(name+'.json')).write_text(json.dumps(x,indent=2),encoding='utf-8')
    return x
snapshot('baseline')
for name,p in [('w3',ROOT/inputs[8]),('w4',ROOT/inputs[-1]),('stable',ROOT/inputs[-2])]:
    run(name+'-check',['git','apply','--check',str(p)],app)
    run(name+'-apply',['git','apply',str(p)],app)
    if name=='w3':
        shutil.copyfile(ROOT/inputs[9],app/'app/assets/engine/pi.tgz')
    s=snapshot(name)
    if s['manifest']!={'assetVersion':13,'piVersion':'1.5.0'} or s['pi_tgz_sha256']!='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c': raise RuntimeError('asset mismatch')
print('WORK='+str(WORK))
