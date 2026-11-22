from pathlib import Path
import hashlib
import json
import subprocess

out=Path(__file__).resolve().parent/'tablet'
adb='D:/Android/sdk/platform-tools/adb.exe'
serial='02888C1205441540'
pkg='com.pipocket.pipoc.lead.debug'
checks=[]
for name,expected in [('probe-transport.bin',bytes(range(256))*257),('image.png',(out.parents[5]/'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/image.png').read_bytes())]:
    p=subprocess.run([adb,'-s',serial,'exec-out','run-as',pkg,'cat','files/probe-fixtures/'+name],capture_output=True,timeout=30)
    actual=p.stdout
    checks.append({'path':name,'exit':p.returncode,'expectedLength':len(expected),'actualLength':len(actual),'exactPrefix':actual==expected[:len(actual)],'firstDifference':next((i for i,(a,b) in enumerate(zip(expected,actual)) if a!=b),None),'actualSha256':hashlib.sha256(actual).hexdigest(),'stderr':p.stderr.decode(errors='replace')})
(out/'TRANSFER-DIAGNOSIS.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
print(json.dumps(checks))
