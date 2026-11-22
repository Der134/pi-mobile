import hashlib,io,json,subprocess,tarfile
from pathlib import Path
out=Path(__file__).resolve().parent
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
pkg='com.pipocket.pipoc.debug'
def run(label,args):
    p=subprocess.run([*adb,*args],capture_output=True,check=True)
    (out/'tablet'/('engine-binding-'+label+'.stdout')).write_bytes(p.stdout)
    (out/'tablet'/('engine-binding-'+label+'.stderr')).write_bytes(p.stderr)
    return p.stdout.decode().strip()
props={key:run(key,['shell','getprop',key]) for key in ['ro.product.model','ro.product.cpu.abi','ro.build.version.release','ro.build.version.sdk']}
asset=out.parent/'W3/candidate/app/assets/engine/pi.tgz'
assert hashlib.sha256(asset.read_bytes()).hexdigest()=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
rows=[]
with tarfile.open(asset) as tar:
    for rel in ['dist/bundle/cli.js','dist/core/agent-session.js','dist/modes/rpc/rpc-mode.js']:
        candidates=[m for m in tar.getmembers() if m.isfile() and (m.name==rel or m.name.endswith('/'+rel))]
        assert len(candidates)==1
        expected=hashlib.sha256(tar.extractfile(candidates[0]).read()).hexdigest()
        actual=run(str(len(rows)),['shell','run-as',pkg,'sha256sum','files/pi-apk/'+rel]).split()[0]
        assert actual==expected
        rows.append({'assetMember':candidates[0].name,'devicePath':'files/pi-apk/'+rel,'expectedSha256':expected,'actualSha256':actual})
(out/'tablet/INSTALLED-ENGINE-FILES.json').write_text(json.dumps({'classification':'FACT','properties':props,'piTgzSha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'files':rows},indent=2),encoding='utf8')
print('BOUND',len(rows),'installed engine files',props)
