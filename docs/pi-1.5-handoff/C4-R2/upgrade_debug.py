import hashlib, json, re, struct, subprocess, tempfile, time, zipfile
from pathlib import Path
out=Path(__file__).resolve().parent
log=out/'tablet'
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
pkg='com.pipocket.pipoc.debug'
def run(label,args):
    result=subprocess.run([*adb,*args],capture_output=True,timeout=180)
    (log/(label+'.stdout')).write_bytes(result.stdout);(log/(label+'.stderr')).write_bytes(result.stderr)
    with (log/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':time.time(),'name':label,'argv':[*adb,*args],'exit':result.returncode})+'\n')
    assert result.returncode==0,(label,result.stdout,result.stderr)
    return result.stdout
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
focus=run('upgrade-focus',['shell','dumpsys','window']).decode()
assert pkg+'/' in next(s for s in focus.splitlines() if 'mCurrentFocus=' in s)
dimensions=run('upgrade-dimensions',['exec-out','screencap','-p'])
assert struct.unpack('>II',dimensions[16:24]) in [(2136,3200),(3200,2136)]
binding=json.loads((out/'consumer-fix/APK-BINDING.json').read_text(encoding='utf8'))
for name in ['analyze','after']:
    assert json.loads((out/'consumer-fix'/ (name+'-command.json')).read_text(encoding='utf8'))['exit']==0
apk=out/'consumer-fix/pipocket-C4-R2-provider-debug.apk'
assert sha(apk)==binding['sha256'] and binding['package']==pkg
with zipfile.ZipFile(apk) as z:assert z.testzip() is None
run('upgrade-stop',['shell','am','force-stop',pkg])
run('upgrade-install',['install','-r','--no-streaming',str(apk)])
run('upgrade-launch',['shell','am','start','-n',pkg+'/com.pipocket.pipocket.MainActivity'])
pid=''
for index in range(12):
    time.sleep(1)
    pid=run('upgrade-pid-'+str(index),['shell','pidof',pkg]).decode().strip()
    assert pid.isdigit()
    raw=run('upgrade-logcat-'+str(index),['logcat','-d','--pid='+pid,'-v','brief'])
    urls=re.findall(rb'(?:Dart VM service is listening on |Observatory listening on )(https?://\S+)',raw)
    if urls:
        (log/'VM-DISCOVERY.json').write_text(json.dumps({'pid':pid,'url':urls[-1].decode(),'source':'upgrade-logcat-'+str(index)+'.stdout'}),encoding='utf8')
        break
root=Path(json.loads((out/'TEMP-OWNERSHIP.json').read_text(encoding='utf8'))['path']).resolve()
assert root.parent==Path(tempfile.gettempdir()).resolve() and root.name.startswith('pipocket-C4-R2-device-')
device_path=run('upgrade-pm-path',['shell','pm','path',pkg]).decode().strip().removeprefix('package:')
assert device_path.startswith('/data/app/') and device_path.endswith('/base.apk')
pulled=root/'base-provider.apk';assert not pulled.exists()
run('upgrade-pull',['pull',device_path,str(pulled)])
hashes=[sha(apk),sha(pulled),sha(apk),sha(pulled)]
assert all(h==binding['sha256'] for h in hashes)
with zipfile.ZipFile(pulled) as z:
    assert z.testzip() is None
    manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
    pi_sha=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
assert manifest=={'assetVersion':13,'piVersion':'1.5.0'} and pi_sha==next(r['sha256'] for r in binding['engineAssets'] if r['path']=='app/assets/engine/pi.tgz')
(log/'INSTALLED-FINAL-APK.json').write_text(json.dumps({'classification':'FACT','sha256':binding['sha256'],'sourceArchiveSha256':binding['sourceArchiveSha256'],
    'deviceBasePath':device_path,'fourDeliveryDeviceReads':hashes,'zipValid':True,'manifest':manifest,'piTgzSha256':pi_sha,'pid':pid},indent=2),encoding='utf8')
print('INSTALLED AND BOUND',binding['sha256'],'VM discovery', (log/'VM-DISCOVERY.json').exists())
