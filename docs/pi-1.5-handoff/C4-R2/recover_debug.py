import json,re,struct,subprocess,sys,time
from pathlib import Path
out=Path(__file__).resolve().parent;name=sys.argv[1];assert name.replace('-','').isalnum()
log=out/'tablet';adb=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540'];pkg='com.pipocket.pipoc.debug'
def run(label,args):
    p=subprocess.run([*adb,*args],capture_output=True,check=True)
    (log/(name+'-'+label+'.stdout')).write_bytes(p.stdout);(log/(name+'-'+label+'.stderr')).write_bytes(p.stderr)
    return p.stdout
window=run('focus',['shell','dumpsys','window']).decode();assert pkg+'/' in next(s for s in window.splitlines() if 'mCurrentFocus=' in s)
png=run('dimension',['exec-out','screencap','-p']);assert struct.unpack('>II',png[16:24]) in [(2136,3200),(3200,2136)]
run('settings-before',['exec-out','run-as',pkg,'cat','files/pihome/settings.json'])
current=log/'VM-DISCOVERY.json'
if current.exists():(log/(name+'-VM-before.json')).write_bytes(current.read_bytes())
run('stop',['shell','am','force-stop',pkg]);run('launch',['shell','am','start','-n',pkg+'/com.pipocket.pipocket.MainActivity'])
for i in range(15):
    time.sleep(1)
    pid=run('pid-'+str(i),['shell','pidof',pkg]).decode().strip();assert pid.isdigit()
    raw=run('logcat-'+str(i),['logcat','-d','--pid='+pid,'-v','brief'])
    urls=re.findall(rb'(?:Dart VM service is listening on |Observatory listening on )(https?://\S+)',raw)
    if urls:
        data=json.dumps({'pid':pid,'url':urls[-1].decode(),'source':name+'-logcat-'+str(i)+'.stdout'})
        (log/(name+'-VM.json')).write_text(data,encoding='utf8');current.write_text(data,encoding='utf8')
        print('RECOVERED debug UI; actual VM PID',pid);break
else:raise RuntimeError('VM URL not observed; preserve UNKNOWN')
