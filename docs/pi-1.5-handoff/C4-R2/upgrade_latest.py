"""Authorized standalone-debug update; no formal-package data access."""
import hashlib,json,re,struct,subprocess,tempfile,time,zipfile
from pathlib import Path
out=Path(__file__).resolve().parent;log=out/'tablet';pkg='com.pipocket.pipoc.debug'
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
def run(label,args):
    label='latest-upgrade-'+label
    p=subprocess.run([*adb,*args],capture_output=True,timeout=180)
    (log/(label+'.stdout')).write_bytes(p.stdout);(log/(label+'.stderr')).write_bytes(p.stderr)
    with (log/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':time.time(),'name':label,'argv':[*adb,*args],'exit':p.returncode})+'\n')
    assert p.returncode==0,(label,p.stderr)
    return p.stdout
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
window=run('focus',['shell','dumpsys','window']).decode()
assert pkg+'/' in next(s for s in window.splitlines() if 'mCurrentFocus=' in s)
png=run('dimensions',['exec-out','screencap','-p'])
assert png[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',png[16:24]) in [(2136,3200),(3200,2136)]
binding=json.loads((out/'hint-fix/APK-BINDING.json').read_text(encoding='utf8'))
apk=out/'hint-fix/pipocket-C4-R2-final-debug.apk'
assert sha(apk)==binding['sha256'] and binding['package']==pkg
assert sha(out/'hint-fix/candidate-source.zip')==binding['sourceArchiveSha256']
for gate in ['analyze-command.json','aggregate-widget-command.json','after-pure-command.json']:
    assert json.loads((out/'hint-fix'/gate).read_text(encoding='utf8'))['exit']==0
assert 'No issues found!' in (out/'hint-fix/analyze.stdout').read_text(encoding='utf8')
assert 'Built build' in (out/'hint-fix/flutter-build.stdout').read_text(encoding='utf8')
with zipfile.ZipFile(apk) as z:assert z.testzip() is None
root=Path(json.loads((out/'TEMP-OWNERSHIP.json').read_text())['path']).resolve()
assert root.parent==Path(tempfile.gettempdir()).resolve() and root.name.startswith('pipocket-C4-R2-device-')
pulled=root/'base-latest.apk';assert not pulled.exists()
current=log/'VM-DISCOVERY.json';(log/'latest-upgrade-VM-before.json').write_bytes(current.read_bytes())
run('stop',['shell','am','force-stop',pkg])
run('install',['install','-r','--no-streaming',str(apk)])
run('launch',['shell','am','start','-n',pkg+'/com.pipocket.pipocket.MainActivity'])
for i in range(15):
    time.sleep(1)
    pid=run('pid-'+str(i),['shell','pidof',pkg]).decode().strip();assert pid.isdigit()
    raw=run('logcat-'+str(i),['logcat','-d','--pid='+pid,'-v','brief'])
    urls=re.findall(rb'(?:Dart VM service is listening on |Observatory listening on )(https?://\S+)',raw)
    if urls:
        data=json.dumps({'pid':pid,'url':urls[-1].decode(),'source':'latest-upgrade-logcat-'+str(i)+'.stdout'})
        (log/'latest-upgrade-VM.json').write_text(data,encoding='utf8');current.write_text(data,encoding='utf8');break
else:raise RuntimeError('New VM service not observed')
device=run('path',['shell','pm','path',pkg]).decode().strip().removeprefix('package:')
assert device.startswith('/data/app/') and device.endswith('/base.apk')
run('pull',['pull',device,str(pulled)])
hashes=[sha(apk),sha(pulled),sha(apk),sha(pulled)];assert all(h==binding['sha256'] for h in hashes)
with zipfile.ZipFile(pulled) as z:
    assert z.testzip() is None
    manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
    pi=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
assert manifest=={'assetVersion':13,'piVersion':'1.5.0'}
assert pi==next(r['sha256'] for r in binding['engineAssets'] if r['path']=='app/assets/engine/pi.tgz')
(log/'INSTALLED-LATEST-APK.json').write_text(json.dumps({'classification':'FACT','sha256':binding['sha256'],'sourceArchiveSha256':binding['sourceArchiveSha256'],'deviceBasePath':device,'fourDeliveryDeviceReads':hashes,'zipValid':True,'manifest':manifest,'piTgzSha256':pi,'pid':pid,'full63AtInstall':'pending; do not promote to pass until final command completion'},indent=2),encoding='utf8')
print('LATEST INSTALLED AND BOUND',binding['sha256'],pid)
