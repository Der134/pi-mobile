import hashlib, json, os, shutil, subprocess, tarfile, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[4]
out=Path(__file__).resolve().parent
log=out/'baseline'
log.mkdir(exist_ok=False)
os.environ['TEMP']=os.environ['TMP']=r'C:\Users\12648\AppData\Local\Temp'
tmp=Path(tempfile.mkdtemp(prefix='pipocket-C2-R4-resume-baseline-'))
repo=tmp/'repo'; repo.mkdir()
(log/'location.txt').write_text(str(tmp),encoding='utf-8')
commands=[]
def run(name,args,cwd):
    p=subprocess.run(args,cwd=cwd,capture_output=True)
    (log/(name+'.stdout')).write_bytes(p.stdout); (log/(name+'.stderr')).write_bytes(p.stderr)
    commands.append({'name':name,'argv':args,'cwd':str(cwd),'exit':p.returncode})
    (log/'commands.json').write_text(json.dumps(commands,indent=2),encoding='utf-8')
    if p.returncode: raise RuntimeError(name+' failed')
    return p.stdout
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
try:
    dirty=run('tracked-status',['git','status','--porcelain=v1','--untracked-files=no'],root/'pipocket')
    if dirty: raise RuntimeError('tracked App changes require explicit comparison')
    files=run('tracked-files',['git','ls-files','-z'],root/'pipocket').decode('utf-8').split('\0')
    if any(Path(x).name.lower()=='auth.json' for x in files): raise RuntimeError('tracked auth.json: abort to protect credentials')
    archive=tmp/'tracked.tar'
    run('archive',['git','archive','--format=tar','--output='+str(archive),'HEAD'],root/'pipocket')
    with tarfile.open(archive) as tar: tar.extractall(repo,filter='data')
    run('init',['git','init','-q'],repo)
    patches=[('w3','docs/pi-1.5-handoff/W3/W3-text.patch'),('w4','docs/pi-1.5-handoff/W4/patches/app-proto/app-proto.patch'),('stable','docs/pi-1.5-handoff/lead/W4-followup/stable-fixes.patch')]
    for name,rel in patches:
        p=root/rel
        run(name+'-check',['git','apply','--check',str(p)],repo)
        run(name+'-apply',['git','apply',str(p)],repo)
        if name=='w3': shutil.copyfile(root/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz',repo/'app/assets/engine/pi.tgz')
    manifest=repo/'app/assets/engine/engine_manifest.json'
    asset=repo/'app/assets/engine/pi.tgz'
    result={'manifest':json.loads(manifest.read_text(encoding='utf-8')),'manifest_sha256':sha(manifest),'pi_tgz_sha256':sha(asset),'patch_sha256':{n:sha(root/p) for n,p in patches}}
    (log/'result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    c3=root/'docs/pi-1.5-handoff/C3/status-tests.patch'
    run('c3-check',['git','apply','--check',str(c3)],repo)
except Exception as e:
    (log/'error.txt').write_text(repr(e),encoding='utf-8')
    raise