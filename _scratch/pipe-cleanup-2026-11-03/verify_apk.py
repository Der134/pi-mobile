from pathlib import Path
import hashlib,json,re,subprocess,zipfile
here=Path(__file__).resolve().parent
location=json.loads((here/'build-location.json').read_text())
apk=Path(location['app'])/'build/app/outputs/flutter-apk/app-debug.apk'
log=(here/'build-4.log').read_text(encoding='utf-8',errors='replace')
assert re.search(r'Built .*app-debug.apk',log),'Build success marker absent'
data=apk.read_bytes()
with zipfile.ZipFile(apk) as z:
 assert z.testzip() is None
 names=z.namelist()
 assert not any(n.endswith('/pi.tgz') or n.endswith('/npm.tgz') for n in names)
 assert any(n.endswith('/fixed_engine.cjs') for n in names)
badging=subprocess.check_output(['D:/Android/sdk/build-tools/36.0.0/aapt.exe','dump','badging',str(apk)],text=True,encoding='utf-8')
permissions=subprocess.check_output(['D:/Android/sdk/build-tools/36.0.0/aapt.exe','dump','permissions',str(apk)],text=True,encoding='utf-8')
pkg=re.search(r"package: name='([^']+)'",badging).group(1)
assert pkg=='com.pipocket.probe1b'
assert 'android.permission.INTERNET' not in permissions
(here/'apk-badging.txt').write_text(badging,encoding='utf-8')
(here/'apk-permissions.txt').write_text(permissions,encoding='utf-8')
result={'package':pkg,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'zip_test':'OK',
        'internet_permission':False,'pi_payload':False,'fixed_child':True}
(here/'apk-verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
