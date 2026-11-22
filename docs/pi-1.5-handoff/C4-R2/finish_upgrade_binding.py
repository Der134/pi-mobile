import hashlib,json,subprocess,tempfile,zipfile
from pathlib import Path
out=Path(__file__).resolve().parent
binding=json.loads((out/'consumer-fix/APK-BINDING.json').read_text(encoding='utf8'))
root=Path(json.loads((out/'TEMP-OWNERSHIP.json').read_text(encoding='utf8'))['path']).resolve()
assert root.parent==Path(tempfile.gettempdir()).resolve() and root.name.startswith('pipocket-C4-R2-device-')
apk=out/'consumer-fix/pipocket-C4-R2-provider-debug.apk';pulled=root/'base-provider.apk'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
hashes=[sha(apk),sha(pulled),sha(apk),sha(pulled)]
assert all(h==binding['sha256'] for h in hashes)
path=(out/'tablet/upgrade-pm-path.stdout').read_text(encoding='utf8').strip().removeprefix('package:')
p=subprocess.run(['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540','shell','sha256sum',path],capture_output=True,check=True)
(out/'tablet/upgrade-device-sha-confirm.stdout').write_bytes(p.stdout)
assert p.stdout.decode().split()[0]==binding['sha256']
with zipfile.ZipFile(pulled) as z:
    assert z.testzip() is None
    manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
    pi_sha=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
assert manifest=={'assetVersion':13,'piVersion':'1.5.0'} and pi_sha=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
(out/'tablet/INSTALLED-FINAL-APK.json').write_text(json.dumps({'classification':'FACT','sha256':binding['sha256'],'sourceArchiveSha256':binding['sourceArchiveSha256'],
    'deviceBasePath':path,'fourDeliveryDeviceReads':hashes,'zipValid':True,'manifest':manifest,'piTgzSha256':pi_sha,
    'probeCorrection':'Initial script reached successful install/pull/hash/zip; missing binding key stopped metadata write. This read-only completion does not reinstall.'},indent=2),encoding='utf8')
print('BOUND actual installed final APK',binding['sha256'])
