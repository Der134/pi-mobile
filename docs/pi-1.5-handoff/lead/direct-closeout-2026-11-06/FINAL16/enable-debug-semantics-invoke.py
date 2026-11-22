from pathlib import Path
import json
import re
import subprocess
import urllib.parse
import urllib.request

out=Path(__file__).resolve().parent/'tablet'
meta=json.loads((out/'VM-FORWARD.json').read_text())
p=subprocess.run(['D:/Android/sdk/platform-tools/adb.exe','-s',meta['serial'],'logcat','-d','--pid='+meta['appPid']],capture_output=True,text=True,timeout=30)
assert p.returncode==0
uri=re.findall(r'Dart VM service is listening on (http://127\.0\.0\.1:\d+/[^\s]+/)',p.stdout)[-1]
base=re.sub(r':\d+/',':'+str(meta['localPort'])+'/',uri)
calls=[]
def rpc(method,**params):
    with urllib.request.urlopen(base+method+'?'+urllib.parse.urlencode(params),timeout=30) as r: data=json.load(r)
    calls.append({'method':method,'params':params,'response':data})
    (out/'DEBUG-SEMANTICS-INVOKE-CALLS.json').write_text(json.dumps(calls,indent=2),encoding='utf8')
    assert 'error' not in data,data
    return data['result']
isolate=next(i['id'] for i in rpc('getVM')['isolates'] if i['name']=='main')
info=rpc('getIsolate',isolateId=isolate)
lib=next(i for i in info['libraries'] if i['uri']=='package:flutter/src/semantics/binding.dart')
library=rpc('getObject',isolateId=isolate,objectId=lib['id'])
cls=next(c for c in library['classes'] if c['name']=='SemanticsBinding')
klass=rpc('getObject',isolateId=isolate,objectId=cls['id'])
field=next(f for f in klass['fields'] if f['name']=='_instance')
field_info=rpc('getObject',isolateId=isolate,objectId=field['id'])
instance=field_info['staticValue']
obj=rpc('getObject',isolateId=isolate,objectId=instance['id'])
notifier=next(f['value']['id'] for f in obj['fields'] if f['decl']['name']=='_semanticsEnabled')
def value():
    data=rpc('getObject',isolateId=isolate,objectId=notifier)
    return next(f['value']['valueAsString'] for f in data['fields'] if f['decl']['name']=='_value')
before=value()
handle=rpc('invoke',isolateId=isolate,targetId=instance['id'],selector='ensureSemantics',argumentIds='[]')
after=value()
assert after=='true'
(out/'DEBUG-SEMANTICS.json').write_text(json.dumps({'before':before,'after':after,'handleId':handle.get('id'),'appPid':meta['appPid'],'package':meta['package'],'serial':meta['serial'],'change':'Invoke existing Flutter ensureSemantics on own debug binding through VM protocol; no code or OS settings changed; no compilation service required'},indent=2),encoding='utf8')
print(json.dumps({'before':before,'after':after,'handleId':handle.get('id')}))
