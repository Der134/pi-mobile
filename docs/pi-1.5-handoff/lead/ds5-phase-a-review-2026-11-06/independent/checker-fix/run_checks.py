"""Real SDK checker tests in a unique D tree; does not build or install."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
import zipfile

OUT = Path(__file__).resolve().parent
PROJECT = Path('F:/workspace/pi-mobile')
WRAPPER = PROJECT/'docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
DS5 = PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16'
SOURCE = PROJECT/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
APK = DS5/'artifacts/pipocket-engine17-ds5precheck-debug.apk'
ROOT = Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('leader-ds5-checker-'+uuid.uuid4().hex)
assert ROOT.parent.resolve()==Path('D:/PiAndroidTemp/workspaces').resolve()
ROOT.mkdir(exist_ok=False)
(ROOT/'owner.json').write_text(json.dumps({'owner':'root/review_ds5_assets','purpose':'checker-fix','root':str(ROOT)}),encoding='utf-8')
LOG = ROOT/'cases'; LOG.mkdir()
def sha(b): return hashlib.sha256(b).hexdigest()
def dump(p,r): p.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def invoke(argv, cwd=OUT):
    return subprocess.run(['cmd.exe','/d','/c',str(WRAPPER),*map(str,argv)],capture_output=True,cwd=cwd)
def record(name,r):
    (LOG/(name+'.stdout.txt')).write_bytes(r.stdout)
    (LOG/(name+'.stderr.txt')).write_bytes(r.stderr)
    return {'exit':r.returncode,'stdoutSha256':sha(r.stdout),'stderrSha256':sha(r.stderr)}

results = {'classification':'FACT','root':str(ROOT),'notRun':['build','device','model','credential access'],'cases':[]}
original_hash = sha((DS5/'scripts/verify_final_apk.py').read_bytes())
manifest_hash = sha((DS5/'SHA256.json').read_bytes())
scripts = ROOT/'scripts'; scripts.mkdir()
shutil.copyfile(DS5/'scripts/verify_final_apk.py',scripts/'verify_final_apk.py')
shutil.copyfile(DS5/'scripts/ops.py',scripts/'ops.py')
patch = OUT/'verify-final-apk-bindings.patch'
for stage,args in [('check',['--check']),('apply',[])]:
    r = invoke(['git','-c','core.autocrlf=false','apply',*args,str(patch)],cwd=ROOT)
    results['patch'+stage.title()] = record('patch-'+stage,r)
    assert r.returncode==0, r.stderr
assert (scripts/'verify_final_apk.py').read_bytes()==(OUT/'verify_final_apk.py').read_bytes()
results['postImageSha256'] = sha((scripts/'verify_final_apk.py').read_bytes())
oldscript = scripts/'old_verify_final_apk.py'
shutil.copyfile(DS5/'scripts/verify_final_apk.py',oldscript)
app = ROOT/'app'; assets = app/'assets/engine'; assets.mkdir(parents=True)
with zipfile.ZipFile(SOURCE) as z:
    for n in ('npm.tgz','lens-assets.tgz','lens-assets-manifest.json'):
        (assets/n).write_bytes(z.read('app/assets/engine/'+n))
    native = app/'android/app/src/main/jniLibs/arm64-v8a'; native.mkdir(parents=True)
    for n in ('libnode.so','libbash.so','libast_grep.so'):
        (native/n).write_bytes(z.read('app/android/app/src/main/jniLibs/arm64-v8a/'+n))
shutil.copyfile(DS5/'after-images/pi-asset17-provisional.tgz',assets/'pi.tgz')
shutil.copyfile(DS5/'after-images/engine_manifest-asset17.json',assets/'engine_manifest.json')
input_map = {p.relative_to(app).as_posix():{'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in app.rglob('*') if p.is_file()}
results['sourceInputs'] = input_map
env = invoke([sys.executable,'-X','utf8','-B','-c',"import os,tempfile,json; f=tempfile.NamedTemporaryFile(delete=False); f.close(); p=f.name; os.unlink(p); print(json.dumps({'TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR'],'actualTemporaryFile':p}))"])
results['environment'] = record('environment',env)
assert env.returncode==0
results['environment']['observed']=json.loads(env.stdout.decode())

base = ['--apk',str(APK),'--source-app',str(app),'--expect-package','com.pipocket.pipoc.ds5precheck.debug',
        '--expect-version-code','253','--expect-cert-sha256','b6cde0ba10e046583dd2d7de3457f94e93017c04dba47b5a18dbec23f2e7ffc3',
        '--expect-asset-version','17']
def case(name,expected,reason=None,change=None,old=False,omit=None,script=None):
    args=base.copy()
    if change:
        flag,value=change; args[args.index(flag)+1]=str(value)
    if omit:
        i=args.index(omit); del args[i:i+2]
    out=LOG/(name+'.json')
    argv=[sys.executable,'-X','utf8','-B',str(script or (oldscript if old else scripts/'verify_final_apk.py')),
          *args,'--phase',name,'--out',str(out)]
    start=time.monotonic(); r=invoke(argv)
    row={'id':name,'argv':argv,'expectedExit':expected,'expectedReason':reason,'oldChecker':old,'durationSeconds':round(time.monotonic()-start,3),**record(name,r)}
    obs=json.loads(out.read_text(encoding='utf-8')) if out.exists() else None
    row['observedProblems']=obs['problems'] if obs else None
    row['pass']=r.returncode==expected and (not reason or (reason in (obs['problems'] if obs else []) or reason in r.stderr.decode('utf-8','replace')))
    if obs and expected==0 and not old:
        row['pass'] &= len(obs['sourceApkBinding']['assets'])==5 and len(obs['sourceApkBinding']['nativeLibraries'])==3 and 'threeWayBinding' not in obs
    results['cases'].append(row)
    dump(ROOT/'RESULT-IN-PROGRESS.json',results)
    print(name,r.returncode,row['pass'],flush=True)
    return row

case('positive',0)
case('wrong-package',1,'package mismatch',('--expect-package','com.wrong.package'))
case('wrong-version-code',1,'versionCode mismatch',('--expect-version-code','254'))
case('wrong-cert',1,'signer certificate does not match expected certificate',('--expect-cert-sha256','0'*64))
case('wrong-asset-version',1,'assetVersion mismatch',('--expect-asset-version','18'))
case('missing-cert',2,'--expect-cert-sha256',omit='--expect-cert-sha256')
case('missing-asset-version',2,'--expect-asset-version',omit='--expect-asset-version')
for label,p,reason in [('lens-manifest',assets/'lens-assets-manifest.json','asset mismatch: lens-assets-manifest.json'),
                       ('npm',assets/'npm.tgz','asset mismatch: npm.tgz'),
                       ('libnode',native/'libnode.so','native mismatch: libnode.so'),
                       ('libbash',native/'libbash.so','native mismatch: libbash.so'),
                       ('libast-grep',native/'libast_grep.so','native mismatch: libast_grep.so')]:
    before=p.read_bytes(); changed=bytes([before[0]^1])+before[1:]; p.write_bytes(changed)
    if label!='npm': case('red-old-tampered-'+label,0,old=True)
    case('green-tampered-'+label,1,reason)
    p.write_bytes(before)
    assert sha(p.read_bytes())==sha(before)
case('red-old-missing-cert',0,omit='--expect-cert-sha256',old=True)

# Preserve real SDK stdout while injecting only the status returned to the checker.
# This proves the exit-code branch without substituting an artificial APK or identity.
inject = ROOT/'inject-aapt-exit.py'
inject.write_text('''import importlib.util,json,sys
from pathlib import Path
target=Path(sys.argv.pop(1)); sys.path.insert(0,str(target.parent))
spec=importlib.util.spec_from_file_location("checker",target); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
real=mod.run_op
def run(*args,**kw):
    rec=real(*args,**kw)
    if args[0].startswith("final-apk-badging-"):
        before=rec["exit"]; rec["exit"]=7
        Path(sys.argv[sys.argv.index("--out")+1]+".injected.json").write_text(json.dumps({"injectedFault":True,"realExit":before,"injectedExit":7,"stdoutLog":rec["stdoutLog"]}),encoding="utf-8")
    return rec
mod.run_op=run
raise SystemExit(mod.main())
''',encoding='utf-8')
for old,label,expected,reason in [(True,'red-old-aapt-nonzero',0,None),(False,'green-aapt-nonzero',1,'aapt badging failed')]:
    target=oldscript if old else scripts/'verify_final_apk.py'
    launcher=ROOT/(label+'-launcher.py')
    launcher.write_text('import runpy,sys\nsys.argv.insert(1,'+repr(str(target))+')\nrunpy.run_path('+repr(str(inject))+',run_name="__main__")\n',encoding='utf-8')
    case(label,expected,reason,old=old,script=launcher)
case('positive-after-negatives',0)
final_map={p.relative_to(app).as_posix():{'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in app.rglob('*') if p.is_file()}
results['sourceRestored']=input_map==final_map
results['sealedCheckerUnchanged']=sha((DS5/'scripts/verify_final_apk.py').read_bytes())==original_hash
results['sealedManifestUnchanged']=sha((DS5/'SHA256.json').read_bytes())==manifest_hash
results['originalCheckerSha256']=original_hash
results['pass']=all(r['pass'] for r in results['cases']) and results['sourceRestored'] and results['sealedCheckerUnchanged'] and results['sealedManifestUnchanged']
dump(ROOT/'CHECKER-TESTS.json',results)
# Durable archive before removing only this freshly owned task tree.
dest=OUT/'evidence'
if dest.exists(): dest=OUT/('evidence-'+ROOT.name)
if dest.exists(): raise RuntimeError('refusing to overwrite evidence directory')
dest.mkdir()
for n in ('cases','evidence'):
    if (ROOT/n).exists(): shutil.copytree(ROOT/n,dest/n)
for n in ('CHECKER-TESTS.json','OPERATIONS.jsonl','owner.json','inject-aapt-exit.py'):
    if (ROOT/n).is_file(): shutil.copyfile(ROOT/n,dest/n)
assert ROOT.parent.resolve()==Path('D:/PiAndroidTemp/workspaces').resolve() and not ROOT.is_symlink()
before_space=shutil.disk_usage('D:/').free
cmd="Remove-Item -LiteralPath '"+str(ROOT)+"' -Recurse -Force -ErrorAction Stop; if (Test-Path -LiteralPath '"+str(ROOT)+"') { exit 1 }"
clean=invoke(['powershell','-NoProfile','-Command',cmd])
cleanup={'root':str(ROOT),'exit':clean.returncode,'stdout':clean.stdout.decode('utf-8','replace'),'stderr':clean.stderr.decode('utf-8','replace'),
         'absent':not ROOT.exists(),'volumeFreeBefore':before_space,'volumeFreeAfter':shutil.disk_usage('D:/').free,'volumeDeltaAttribution':'UNKNOWN; concurrent activity'}
dump(OUT/'CLEANUP.json',cleanup)
print(json.dumps({'pass':results['pass'],'caseCount':len(results['cases']),'cleanup':cleanup},ensure_ascii=False,indent=2))
raise SystemExit(0 if results['pass'] and clean.returncode==0 and cleanup['absent'] else 1)
