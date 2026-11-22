from pathlib import Path
import datetime,hashlib,json,subprocess,tempfile

out=Path(__file__).resolve().parent
out.mkdir(exist_ok=True)
session=out/'SESSION.json'
if not session.exists():
    work=Path(tempfile.mkdtemp(prefix='pipocket-direct-fixes-'))
    session.write_text(json.dumps({'root':str(work),'started':datetime.datetime.now().astimezone().isoformat(),'authorization':'User explicitly asks leader to directly fix all issues; prior authorization permits switching to needed apps. No paid provider calls or user credentials used in these probes.'},ensure_ascii=False,indent=2),encoding='utf8')
adb='D:/Android/sdk/platform-tools/adb.exe'
rows=[]
for serial in ['3B1647011PA00000','02888C1205441540']:
    result={'serial':serial}
    for label,args,keys in [
      ('focus',['shell','dumpsys','window'],['mCurrentFocus=']),
      ('activity',['shell','dumpsys','activity','activities'],['topResumedActivity=','mResumedActivity']),
      ('keyguard',['shell','dumpsys','window','policy'],['keyguardShowing=','mShowingLockscreen','showing=','isKeyguardShowing','mKeyguardOccluded']),
      ('power',['shell','dumpsys','power'],['mWakefulness=','Display Power: state=']),
      ('debug',['shell','pm','path','com.pipocket.pipoc.debug'],['package:']),
      ('ime',['shell','settings','get','secure','default_input_method'],None),
    ]:
        r=subprocess.run([adb,'-s',serial,*args],capture_output=True,timeout=30)
        raw=r.stdout.decode('utf8',errors='replace')
        selected=raw.strip() if keys is None else [l.strip() for l in raw.splitlines() if any(k in l for k in keys)]
        result[label]={'exit':r.returncode,'stdoutBytes':len(r.stdout),'selected':selected,'stderr':r.stderr.decode('utf8',errors='replace')[:300]}
    rows.append(result)
record={'at':datetime.datetime.now().astimezone().isoformat(),'adbSha256':hashlib.sha256(Path(adb).read_bytes()).hexdigest(),'devices':rows,'inputPerformed':False}
(out/'preflight.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(record,ensure_ascii=False,indent=2))
