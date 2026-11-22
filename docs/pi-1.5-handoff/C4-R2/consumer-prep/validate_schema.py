"""Validate prepared fake models through the installed JSON server, serving fixed local schema bytes only."""
from pathlib import Path
import hashlib
import json
import os
import queue
import shutil
import subprocess
import tempfile
import threading
import zipfile

OUT=Path(__file__).resolve().parent
SERVER=Path('F:/Programs/Microsoft VS Code/261c84cb1e/resources/app/extensions/json-language-features/server/dist/node/jsonServerMain.js')
NODE=Path(shutil.which('node'))
schema_raw=(OUT/'sources/models.schema.json').read_bytes()
sha=lambda raw:hashlib.sha256(raw).hexdigest()
assert sha(schema_raw)=='c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75'
assert sha(SERVER.read_bytes())=='b5425799cbb01710aa2f1ca48fd215d16e9c0d0d6f86447e2faeeaf5582d61e6'
owned=Path(tempfile.mkdtemp(prefix='pipocket-C4-R2-consumer-prep-')).resolve()
protocol=[];incoming=queue.Queue();stderr=[];request_id=0;schema_requests=[];denied=[]
env=dict(os.environ);env.pop('VSCODE_L10N_BUNDLE_LOCATION',None)
proc=subprocess.Popen([str(NODE),str(SERVER),'--stdio'],cwd=owned,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def receive():
    while True:
        headers={}
        while True:
            line=proc.stdout.readline()
            if not line:return
            if line in (b'\r\n',b'\n'):break
            k,v=line.decode('ascii').split(':',1);headers[k.lower()]=v.strip()
        msg=json.loads(proc.stdout.read(int(headers['content-length'])))
        protocol.append({'direction':'server-to-client','message':msg});incoming.put(msg)
threading.Thread(target=receive,daemon=True).start()
def read_stderr():
    while True:
        data=proc.stderr.read(4096)
        if not data:return
        stderr.append(data)
threading.Thread(target=read_stderr,daemon=True).start()
def send(msg):
    protocol.append({'direction':'client-to-server','message':msg})
    raw=json.dumps(msg,ensure_ascii=False).encode('utf8')
    proc.stdin.write(f'Content-Length: {len(raw)}\r\n\r\n'.encode('ascii')+raw);proc.stdin.flush()
def notify(method,params):send({'jsonrpc':'2.0','method':method,'params':params})
def request(method,params):
    global request_id
    request_id+=1;ident=request_id;send({'jsonrpc':'2.0','id':ident,'method':method,'params':params})
    while True:
        msg=incoming.get(timeout=20)
        if 'method' in msg and 'id' in msg:
            if msg['method']=='vscode/content':
                arg=msg.get('params');uri=arg[0] if isinstance(arg,list) else arg;schema_requests.append(uri)
                if uri=='https://pi.dev/schemas/models.schema.json':
                    send({'jsonrpc':'2.0','id':msg['id'],'result':schema_raw.decode('utf8')})
                else:
                    denied.append(uri);send({'jsonrpc':'2.0','id':msg['id'],'error':{'code':-32602,'message':'Only fixed local models schema bytes may be served'}})
            else:send({'jsonrpc':'2.0','id':msg['id'],'error':{'code':-32601,'message':'Unsupported isolated-client method'}})
        elif msg.get('id')==ident:
            assert 'error' not in msg,msg
            return msg.get('result')
results=[]
try:
    request('initialize',{'processId':os.getpid(),'rootUri':owned.as_uri(),'capabilities':{},'initializationOptions':{'handledSchemaProtocols':[],'provideFormatter':False}})
    notify('initialized',{})
    for name in ['models.seed.json','models.expected-saved.json','models.expected-cleared.json']:
        raw=(OUT/name).read_bytes();file=owned/name;file.write_bytes(raw);uri=file.as_uri()
        notify('textDocument/didOpen',{'textDocument':{'uri':uri,'languageId':'json','version':1,'text':raw.decode('utf8')}})
        diagnostics=request('json/validate',[uri])
        results.append({'fixture':name,'sha256':sha(raw),'diagnostics':diagnostics})
        assert diagnostics==[],results[-1]
        notify('textDocument/didClose',{'textDocument':{'uri':uri}})
    request('shutdown',None);notify('exit',None);proc.wait(timeout=5)
    assert proc.returncode==0 and not denied
finally:
    if proc.poll() is None:proc.kill();proc.wait(timeout=5)
    (OUT/'schema-validation.protocol.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in protocol)+'\n',encoding='utf8')
    (OUT/'schema-validation.stderr.txt').write_bytes(b''.join(stderr))
    with zipfile.ZipFile(OUT/'schema-validation.fixtures.zip','w',zipfile.ZIP_DEFLATED) as archive:
        for f in sorted(owned.iterdir()):
            if f.is_file():archive.write(f,f.name)
    assert zipfile.ZipFile(OUT/'schema-validation.fixtures.zip').testzip() is None
    assert owned.parent==Path(tempfile.gettempdir()).resolve() and owned.name.startswith('pipocket-C4-R2-consumer-prep-')
    shutil.rmtree(owned)
    result={'classification':'FACT','scope':'Fixed-schema validation of prepared fake fixtures, not device or model API verification',
        'server':str(SERVER),'serverSha256':sha(SERVER.read_bytes()),'installedVersion':json.loads((SERVER.parents[5]/'package.json').read_text(encoding='utf8'))['version'],
        'schemaSha256':sha(schema_raw),'schemaRequests':schema_requests,'deniedSchemaRequests':denied,'rows':results,'serverExitCode':proc.returncode,
        'tempDeleted':not owned.exists(),'deviceActions':0,'realUserConfigReads':0}
    (OUT/'SCHEMA-VALIDATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'classification':'FACT','schemaValidFixtures':len(results),'deniedSchemaRequests':denied,'tempDeleted':not owned.exists()}))
