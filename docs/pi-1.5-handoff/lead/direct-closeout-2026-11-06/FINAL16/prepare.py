from pathlib import Path
import datetime, hashlib, json, os, shutil, subprocess, tarfile, tempfile

OUT = Path(__file__).resolve().parent
PROJECT = OUT.parents[4]
SOURCE = Path(json.loads((OUT.parent/'TEMP.json').read_text())['repo'])
PI = json.loads((OUT.parent/'PI-V2-REPACK.json').read_text())
assert PI['finalFiles'] == 6422
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(SOURCE/'app/assets/engine/pi.tgz') == PI['sha256']
WORK = Path(tempfile.mkdtemp(prefix='pipocket-final16-runtime-20261106-'))
APP = WORK/'repo/app'
APP.mkdir(parents=True)
(OUT/'TEMP.json').write_text(json.dumps({'root':str(WORK),'repo':str(WORK/'repo'),'source':str(SOURCE),'at':datetime.datetime.now().astimezone().isoformat(),'owner':'final_runtime_validation only'},indent=2),encoding='utf8')
for name in ['lib','test','assets']:
    shutil.copytree(SOURCE/'app'/name, APP/name)
for name in ['pubspec.yaml','pubspec.lock','analysis_options.yaml']:
    shutil.copyfile(SOURCE/'app'/name,APP/name)
rows=[]
for p in sorted(APP.rglob('*')):
    if not p.is_file(): continue
    assert p.name.lower() != 'auth.json'
    rel=p.relative_to(WORK/'repo')
    actual=sha(p); assert actual==sha(SOURCE/rel)
    rows.append({'path':rel.as_posix(),'bytes':p.stat().st_size,'sha256':actual})
(OUT/'SOURCE-BEFORE.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
engine=WORK/'engine'
engine.mkdir()
with tarfile.open(APP/'assets/engine/pi.tgz') as t:
    t.extractall(engine,filter='data')
assert sum(1 for p in engine.rglob('*') if p.is_file())==PI['finalFiles']
shutil.copytree(engine,WORK/'engine-module')
for label,src in [('provider',PROJECT/'docs/pi-1.5-handoff/C4-R2/consumer-prep/models.seed.json'),('model',PROJECT/'docs/pi-1.5-handoff/C4-R2/model-fix/fixture-engine.js')]:
    target=WORK/('models.seed.json' if label=='provider' else 'fixture-engine.js')
    shutil.copyfile(src,target)
traces=[]
for name in ['abort','success']:
    src=PROJECT/f'docs/pi-1.5-handoff/C3-R3/phone-c1-trace-{name}/engine-rpc-trace.jsonl'
    dst=WORK/f'traces/trace-{name}/engine-rpc-trace.jsonl'
    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    traces.append({'source':str(src),'copy':str(dst),'sha256':sha(src),'bytes':src.stat().st_size,'copyMatch':sha(src)==sha(dst),'type':'archived actual device engine RPC trace; unmodified bytes'})
(OUT/'FIXTURE-SOURCES.json').write_text(json.dumps({'traces':traces,'modelsSeed':{'source':str(PROJECT/'docs/pi-1.5-handoff/C4-R2/consumer-prep/models.seed.json'),'sha256':sha(WORK/'models.seed.json')},'modelEngine':{'source':str(PROJECT/'docs/pi-1.5-handoff/C4-R2/model-fix/fixture-engine.js'),'sha256':sha(WORK/'fixture-engine.js')},'pi':PI,'nativeScope':'Actual Windows Node copied as libnode.so at explicit platform boundary. Android native libraries are assets copied by actual ensureLibs but not executed by host.'},indent=2),encoding='utf8')
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
private=WORK/'test-temp';private.mkdir()
env.update(TEMP=str(private),TMP=str(private),TMPDIR=str(private),DART_SUPPRESS_ANALYTICS='true',FLUTTER_SUPPRESS_ANALYTICS='true')
argv=['F:/flutter-sdk/bin/flutter.bat','pub','get','--offline','--enforce-lockfile']
before=(APP/'pubspec.lock').read_bytes()
r=subprocess.run(argv,cwd=APP,env=env,capture_output=True,timeout=120)
(OUT/'PUB.stdout').write_bytes(r.stdout);(OUT/'PUB.stderr').write_bytes(r.stderr)
after=(APP/'pubspec.lock').read_bytes()
assert before.replace(b'\r\n',b'\n')==after.replace(b'\r\n',b'\n')
(APP/'pubspec.lock').write_bytes(before)
(OUT/'PUB.json').write_text(json.dumps({'argv':argv,'cwd':str(APP),'exit':r.returncode,'originalLockSha256':hashlib.sha256(before).hexdigest(),'resolvedLockSha256':hashlib.sha256(after).hexdigest(),'semanticLockStable':True,'restoredExactOriginalBytes':True},indent=2),encoding='utf8')
assert r.returncode==0,r.stderr
print(json.dumps({'work':str(WORK),'copiedFiles':len(rows),'piFiles':PI['finalFiles'],'pubExit':r.returncode}),flush=True)
