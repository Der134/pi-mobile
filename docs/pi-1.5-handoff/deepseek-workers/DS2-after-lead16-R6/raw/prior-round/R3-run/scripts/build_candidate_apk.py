import hashlib, json, os, shutil, subprocess, zipfile
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'); EV=WS/'evidence'
APK=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/pipocket-engine16-lead-debug.apk')
BT=Path('D:/Android/sdk/build-tools'); bt=sorted([p for p in BT.iterdir() if p.is_dir()])[-1]
res={'buildTools':str(bt)}
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
# 1. debug keystore
ks=WS/'work'/'debug.keystore'
if not ks.exists():
    r=subprocess.run(['C:\\Program Files\\Java\\jdk-22\\bin\\keytool.exe','-genkeypair','-keystore',str(ks),'-storepass','android','-keypass','android','-alias','androiddebugkey','-keyalg','RSA','-keysize','2048','-validity','10000','-dname','CN=Android Debug,O=Android,C=US'],capture_output=True,timeout=180)
    res['keytool']={'exit':r.returncode,'err':(r.stderr or b'').decode('utf-8','replace')[:300]}
# 2. rebuild apk with new assets
ENG=WS/'work'/'source'/'app'/'assets'/'engine'
out=WS/'work'/'candidate-r3-unsigned.apk'
zin=zipfile.ZipFile(APK)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as zo:
    for it in zin.infolist():
        data=zin.read(it.filename)
        if it.filename=='assets/flutter_assets/assets/engine/lens-assets.tgz':
            data=(ENG/'lens-assets.tgz').read_bytes()
        elif it.filename=='assets/flutter_assets/assets/engine/lens-assets-manifest.json':
            data=(ENG/'lens-assets-manifest.json').read_bytes()
        zo.writestr(it, data)
zin.close()
res['unsigned']={'bytes':out.stat().st_size,'sha256':sha_file(out)}
# 3. zipalign + sign
al=WS/'work'/'candidate-r3-aligned.apk'
r=subprocess.run([str(bt/'zipalign.exe'),'-p','-f','4',str(out),str(al)],capture_output=True,timeout=300)
res['zipalign']={'exit':r.returncode,'err':(r.stderr or b'').decode('utf-8','replace')[:300]}
signed=WS/'work'/'candidate-r3-debug.apk'
r=subprocess.run([str(bt/'apksigner.bat'),'sign','--ks',str(ks),'--ks-pass','pass:android','--key-pass','pass:android','--ks-key-alias','androiddebugkey','--out',str(signed),str(al)],capture_output=True,timeout=600)
res['sign']={'exit':r.returncode,'err':((r.stderr or b'')+(r.stdout or b'')).decode('utf-8','replace')[:600]}
if signed.exists():
    res['signed']={'path':str(signed),'bytes':signed.stat().st_size,'sha256':sha_file(signed)}
    v=subprocess.run([str(bt/'apksigner.bat'),'verify','--print-certs',str(signed)],capture_output=True,timeout=300)
    res['verify']={'exit':v.returncode,'out':((v.stdout or b'')+(v.stderr or b'')).decode('utf-8','replace')[:800]}
(EV/'apk-r3.json').write_text(json.dumps(res,indent=2),encoding='utf-8')
print(json.dumps(res, indent=1)[:2500])