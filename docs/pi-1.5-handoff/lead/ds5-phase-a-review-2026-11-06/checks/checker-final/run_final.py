"""Real APK positive and explicitly timed input-race tests; no devices/builds."""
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

OUT=Path(__file__).resolve().parent
LEAD=OUT.parents[1]
PROJECT=Path('F:/workspace/pi-mobile')
ENTRY=PROJECT/'docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
DS5=PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16'
SOURCE=PROJECT/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
SEALED_APK=DS5/'artifacts/pipocket-engine17-ds5precheck-debug.apk'
ROOT=Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('leader-checker-final-'+uuid.uuid4().hex)
assert ROOT.parent.resolve()==Path('D:/PiAndroidTemp/workspaces').resolve()
ROOT.mkdir(exist_ok=False)
def sha(b): return hashlib.sha256(b).hexdigest()
def hashfile(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def run(argv,cwd=OUT): return subprocess.run(['cmd.exe','/d','/c',str(ENTRY),*map(str,argv)],cwd=cwd,capture_output=True)
def logs(name,r):
    (ROOT/(name+'.stdout.txt')).write_bytes(r.stdout);(ROOT/(name+'.stderr.txt')).write_bytes(r.stderr)
    return {'exit':r.returncode,'stdoutSha256':sha(r.stdout),'stderrSha256':sha(r.stderr)}
owner={'owner':'root/review_ds5_assets','purpose':'final checker input stability','root':str(ROOT)}
dump(ROOT/'owner.json',owner)
scripts=ROOT/'scripts';scripts.mkdir()
shutil.copyfile(DS5/'scripts/verify_final_apk.py',scripts/'verify_final_apk.py')
shutil.copyfile(LEAD/'files/scripts/ops.py',scripts/'ops.py')
expected_ops=hashfile(DS5/'scripts/ops.py')
assert hashfile(scripts/'ops.py')==expected_ops
res={'classification':'FACT','root':str(ROOT),'cases':[],'sourceApk':'own copy of sealed DS5 provisional APK','notRun':['build','device','model','credential access']}
for stage,opts in [('check',['--check']),('apply',[])]:
    r=run(['git','-c','core.autocrlf=false','apply',*opts,str(LEAD/'patches/verify-final-apk.patch')],cwd=ROOT)
    res['patch'+stage.title()]=logs('patch-'+stage,r);assert r.returncode==0,r.stderr
assert (scripts/'verify_final_apk.py').read_bytes()==(LEAD/'files/scripts/verify_final_apk.py').read_bytes()
res['candidateSha256']=hashfile(scripts/'verify_final_apk.py');res['opsSha256']=expected_ops
apk=ROOT/'candidate.apk';shutil.copyfile(SEALED_APK,apk)
app=ROOT/'app';assets=app/'assets/engine';assets.mkdir(parents=True)
native=app/'android/app/src/main/jniLibs/arm64-v8a';native.mkdir(parents=True)
with zipfile.ZipFile(SOURCE) as z:
    for n in ('npm.tgz','lens-assets.tgz','lens-assets-manifest.json'):
        (assets/n).write_bytes(z.read('app/assets/engine/'+n))
    for n in ('libnode.so','libbash.so','libast_grep.so'):
        (native/n).write_bytes(z.read('app/android/app/src/main/jniLibs/arm64-v8a/'+n))
for src,dest in [('pi-asset17-provisional.tgz','pi.tgz'),('engine_manifest-asset17.json','engine_manifest.json')]:
    shutil.copyfile(DS5/'after-images'/src,assets/dest)
source_map={p.relative_to(app).as_posix():{'sha256':hashfile(p),'bytes':p.stat().st_size} for p in app.rglob('*') if p.is_file()}
res['sourceInputs']=source_map;res['initialApkSha256']=hashfile(apk)
assert res['initialApkSha256']==hashfile(SEALED_APK)
base=['--apk',str(apk),'--source-app',str(app),'--expect-package','com.pipocket.pipoc.ds5precheck.debug',
      '--expect-version-code','253','--expect-cert-sha256','b6cde0ba10e046583dd2d7de3457f94e93017c04dba47b5a18dbec23f2e7ffc3','--expect-asset-version','17']
inject=ROOT/'inject-final-input.py'
inject.write_text('''from pathlib import Path
import importlib.util,json,sys,datetime
checker,target,action,call,event=sys.argv[1:6];del sys.argv[1:6]
target=Path(target).resolve();call=int(call);sys.path.insert(0,str(Path(checker).parent))
spec=importlib.util.spec_from_file_location("checker",checker);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
real=m.sha_file;hits=0
def sha_file(p,*args,**kwargs):
    global hits
    if Path(p).resolve()==target:
        hits+=1
        if hits==call:
            initial=real(target);size=target.stat().st_size
            if action=="rewrite":
                with target.open("r+b") as f:
                    b=f.read(1);f.seek(0);f.write(bytes([b[0]^1]))
            elif action=="disappear":target.unlink()
            else:raise ValueError(action)
            record={"injectedFault":True,"target":str(target),"action":action,"shaFileCallForTarget":hits,
                    "injectionPoint":"immediately before finalInputRecheck sha_file read", "initialSha256":initial,"initialBytes":size,
                    "afterSha256":real(target) if target.exists() else None,"existsAfter":target.exists(),
                    "observedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()}
            Path(event).write_text(json.dumps(record,indent=2),encoding="utf-8")
    return real(p,*args,**kwargs)
m.sha_file=sha_file
raise SystemExit(m.main())
''',encoding='utf-8')
def case(name,expected,target=None,action=None,label=None):
    out=ROOT/(name+'.json');event=ROOT/(name+'.injection.json')
    args=[sys.executable,'-X','utf8','-B']
    if target:
        args += [str(inject),str(scripts/'verify_final_apk.py'),str(target),action,'2' if target==apk else '1',str(event)]
    else:args += [str(scripts/'verify_final_apk.py')]
    args += base+['--phase',name,'--out',str(out)]
    before=time.monotonic();r=run(args)
    row={'id':name,'expectedExit':expected,'argv':args,'durationSeconds':round(time.monotonic()-before,3),**logs(name,r)}
    observed=json.loads(out.read_text(encoding='utf-8'))
    row['observedProblems']=observed['problems'];row['recheckCount']=len(observed['finalInputRecheck'])
    row['pass']=r.returncode==expected and row['recheckCount']==9 and observed['apkFile']['sha256']==res['initialApkSha256']
    if target:
        fault=json.loads(event.read_text(encoding='utf-8'));row['injection']=fault
        reason=('input changed during checks: ' if action=='rewrite' else 'input unavailable during final recheck: ')+label
        row['expectedReason']=reason
        row['pass'] &= reason in observed['problems'] and not observed['finalInputRecheck'][label]['unchanged']
        row['pass'] &= observed['finalInputRecheck'][label]['initial']['sha256']==fault['initialSha256']
    else:row['pass'] &= not observed['problems'] and all(v['unchanged'] for v in observed['finalInputRecheck'].values())
    res['cases'].append(row);dump(ROOT/'IN-PROGRESS.json',res)
    print(name,r.returncode,row['pass'],flush=True)

case('positive',0)
for action in ('rewrite','disappear'):
    case('late-apk-'+action,1,apk,action,'apk')
    shutil.copyfile(SEALED_APK,apk)
    assert hashfile(apk)==res['initialApkSha256']
for action in ('rewrite','disappear'):
    p=assets/'engine_manifest.json';before=p.read_bytes()
    case('late-source-'+action,1,p,action,'asset:engine_manifest.json');p.write_bytes(before)
for action in ('rewrite','disappear'):
    p=native/'libbash.so';backup=ROOT/'native-backup.bin';shutil.copyfile(p,backup)
    case('late-native-'+action,1,p,action,'native:libbash.so');shutil.copyfile(backup,p);backup.unlink()
case('positive-after-faults',0)
res['inputsRestored']=source_map=={p.relative_to(app).as_posix():{'sha256':hashfile(p),'bytes':p.stat().st_size} for p in app.rglob('*') if p.is_file()}
res['ownApkRestored']=hashfile(apk)==res['initialApkSha256']
res['sealedApkStillMatches']=hashfile(SEALED_APK)==res['initialApkSha256']
res['pass']=all(c['pass'] for c in res['cases']) and res['inputsRestored'] and res['ownApkRestored'] and res['sealedApkStillMatches']
dump(ROOT/'FINAL-CHECKER-TESTS.json',res)
destination=OUT/('evidence-'+ROOT.name)
destination.mkdir(exist_ok=False)
for p in ROOT.iterdir():
    if p.is_file() and p.suffix in ('.json','.jsonl','.txt','.py'):shutil.copyfile(p,destination/p.name)
if (ROOT/'evidence').exists():shutil.copytree(ROOT/'evidence',destination/'ops-logs')
assert ROOT.parent.resolve()==Path('D:/PiAndroidTemp/workspaces').resolve() and not ROOT.is_symlink()
command="Remove-Item -LiteralPath '"+str(ROOT)+"' -Recurse -Force -ErrorAction Stop; if (Test-Path -LiteralPath '"+str(ROOT)+"') { exit 1 }"
free_before=shutil.disk_usage('D:/').free
r=run(['powershell','-NoProfile','-Command',command])
cleanup={'root':str(ROOT),'owner':owner,'exit':r.returncode,'stdout':r.stdout.decode('utf-8','replace'),'stderr':r.stderr.decode('utf-8','replace'),'absent':not ROOT.exists(),
         'volumeFreeBefore':free_before,'volumeFreeAfter':shutil.disk_usage('D:/').free,'volumeDeltaAttribution':'UNKNOWN; concurrent activity'}
dump(destination/'CLEANUP.json',cleanup)
dump(OUT/'LATEST.json',{'evidenceDirectory':str(destination),'candidateSha256':res['candidateSha256'],'caseCount':len(res['cases']),'pass':res['pass'],'cleanup':cleanup})
print(json.dumps({'pass':res['pass'],'count':len(res['cases']),'evidence':str(destination),'cleanup':cleanup},indent=2))
raise SystemExit(0 if res['pass'] and r.returncode==0 and cleanup['absent'] else 1)
