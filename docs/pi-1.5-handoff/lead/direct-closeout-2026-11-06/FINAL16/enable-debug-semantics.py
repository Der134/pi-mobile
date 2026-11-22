from pathlib import Path
import hashlib
import json
import re
import subprocess
import urllib.parse
import urllib.request

out=Path(__file__).resolve().parent/'tablet'
adb='D:/Android/sdk/platform-tools/adb.exe'
serial='02888C1205441540'
pkg='com.pipocket.pipoc.lead.debug'
def command(tail):
    p=subprocess.run([adb,'-s',serial,*tail],capture_output=True,timeout=30)
    assert p.returncode==0,p.stderr
    return p.stdout.decode()
pid=command(['shell','pidof',pkg]).strip()
assert pid.isdecimal()
log=command(['logcat','-d','--pid='+pid])
matches=re.findall(r'Dart VM service is listening on (http://127\.0\.0\.1:(\d+)/[^\s]+/)',log)
assert len(set(matches))==1
uri,remote_port=matches[-1]
local_port=command(['forward','tcp:0','tcp:'+remote_port]).strip()
assert local_port.isdecimal()
base=uri.replace(':'+remote_port+'/',':'+local_port+'/')
(out/'VM-FORWARD.json').write_text(json.dumps({'serial':serial,'package':pkg,'appPid':pid,'localPort':int(local_port),'remotePort':int(remote_port),'scope':'Own isolated debug VM only; no system accessibility settings changed'},indent=2),encoding='utf8')
calls=[]
def rpc(method,**params):
    with urllib.request.urlopen(base+method+'?'+urllib.parse.urlencode(params),timeout=30) as r:
        data=json.load(r)
    calls.append({'method':method,'params':params,'response':data})
    (out/'DEBUG-SEMANTICS-CALLS.json').write_text(json.dumps(calls,indent=2),encoding='utf8')
    assert 'error' not in data,data
    return data['result']
vm=rpc('getVM')
isolates=[i for i in vm['isolates'] if i.get('name')=='main']
assert len(isolates)==1
isolate=isolates[0]['id']
root=rpc('getIsolate',isolateId=isolate)['rootLib']['id']
before=rpc('evaluate',isolateId=isolate,targetId=root,expression='WidgetsBinding.instance.semanticsEnabled')
handle=rpc('evaluate',isolateId=isolate,targetId=root,expression='WidgetsBinding.instance.ensureSemantics()')
after=rpc('evaluate',isolateId=isolate,targetId=root,expression='WidgetsBinding.instance.semanticsEnabled')
assert after.get('valueAsString')=='true'
(out/'DEBUG-SEMANTICS.json').write_text(json.dumps({'before':before,'after':after,'handleId':handle.get('id'),'appPid':pid,'package':pkg,'serial':serial,'change':'Held the existing Flutter debug process semantics handle through VM service; business code and APK unchanged; no OS settings changed','flutterBindingSourceSha256':hashlib.sha256(Path('F:/flutter-sdk/packages/flutter/lib/src/semantics/binding.dart').read_bytes()).hexdigest()},indent=2),encoding='utf8')
print(json.dumps({'before':before.get('valueAsString'),'after':after.get('valueAsString'),'appPid':pid}))
