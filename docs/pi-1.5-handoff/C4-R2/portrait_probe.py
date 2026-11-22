"""Temporarily lock owned tablet display portrait; preserve exact rotation policy."""
import json,struct,subprocess,time
from pathlib import Path
out=Path(__file__).resolve().parent;log=out/'tablet';adb=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
def run(label,args):
    p=subprocess.run([*adb,*args],capture_output=True,timeout=60)
    (log/('portrait-'+label+'.stdout')).write_bytes(p.stdout);(log/('portrait-'+label+'.stderr')).write_bytes(p.stderr)
    with (log/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':time.time(),'name':'portrait-'+label,'argv':[*adb,*args],'exit':p.returncode})+'\n')
    assert p.returncode==0,(label,p.stderr)
    return p.stdout
window=run('focus',['shell','dumpsys','window']).decode();assert 'com.pipocket.pipoc.debug/' in next(s for s in window.splitlines() if 'mCurrentFocus=' in s)
png=run('dimensions',['exec-out','screencap','-p']);assert struct.unpack('>II',png[16:24])==(3200,2136)
record={key:run(key,['shell',*command]).decode().strip() for key,command in {
 'userRotation':['wm','user-rotation'],'accelerometer':['settings','get','system','accelerometer_rotation'],'rotationValue':['settings','get','system','user_rotation']}.items()}
assert not (log/'ROTATION-BEFORE.json').exists()
(log/'ROTATION-BEFORE.json').write_text(json.dumps(record,indent=2),encoding='utf8')
run('lock',['shell','wm','user-rotation','lock','0'])
print(json.dumps(record))
