"""Exercise the installed VS Code JSON language server; no external network/file reads."""
import copy
import hashlib
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import tempfile
import threading
import time
import zipfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
SCHEMA = ROOT / 'docs/pi-1.5-handoff/C1-R5/consumers/sources/official/models.schema.json'
FIELDS = ROOT / 'docs/pi-1.5-handoff/C4-R1/schema-audit/FIELD-44.json'
SERVER = Path('F:/Programs/Microsoft VS Code/261c84cb1e/resources/app/extensions/json-language-features/server/dist/node/jsonServerMain.js')
APP = SERVER.parents[5]
NODE = Path(shutil.which('node'))

def digest(data):
    return hashlib.sha256(data).hexdigest()

def dump(name, value):
    (OUT/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf8')

schema_raw = SCHEMA.read_bytes()
schema = json.loads(schema_raw)
rows = json.loads(FIELDS.read_text(encoding='utf8'))['rows']
temp_root = Path(tempfile.mkdtemp(prefix='pipocket-c4-json-ls-')).resolve()
schema_uri = SCHEMA.resolve().as_uri()
allowed_schema_uris = {schema_uri}

def resolve(node):
    while '$ref' in node:
        ref = node['$ref']
        assert ref.startswith('#/')
        target = schema
        for part in ref[2:].split('/'):
            target = target[part.replace('~1','/').replace('~0','~')]
        node = target
    return node

def value(node):
    node = resolve(node)
    if 'const' in node: return node['const']
    if 'enum' in node: return node['enum'][0]
    if 'anyOf' in node: return value(node['anyOf'][0])
    if 'oneOf' in node: return value(node['oneOf'][0])
    kind = node.get('type')
    if isinstance(kind,list): kind = kind[0]
    if kind == 'object' or 'properties' in node:
        return {key:value(node['properties'][key]) for key in node.get('required',[]) if key in node.get('properties',{})}
    if kind == 'array': return [value(node.get('items', {'type':'string'}))]
    if kind == 'boolean': return False
    if kind in ('integer','number'): return max(1,node.get('minimum',1))
    if kind == 'null': return None
    return 'probe'

def path_tokens(path):
    parts = []
    for part in path.split('.'):
        for old,new in [('<provider>','probe-c4'),('<modelId>','probe-model'),('<key>','probe-key')]:
            part = part.replace(old,new)
        if part.endswith('[]'): parts.extend([part[:-2],0])
        else: parts.append(part)
    return tuple(parts)

sample = {'$schema':schema_uri, 'providers':{'probe-c4':{'name':'C4 isolated sample','baseUrl':'http://127.0.0.1:1/v1','api':'openai-completions','models':[{'id':'probe-model','name':'Probe model'}]}}}
def put(tokens, entry):
    cur = sample
    for i,key in enumerate(tokens[:-1]):
        nxt = tokens[i+1]
        if isinstance(key,int):
            while len(cur)<=key: cur.append({} if not isinstance(nxt,int) else [])
            cur = cur[key]
        else:
            if key not in cur: cur[key] = [] if isinstance(nxt,int) else {}
            cur = cur[key]
    if tokens == ('$schema',): return
    key = tokens[-1]
    if isinstance(key,int):
        while len(cur)<=key: cur.append(None)
    cur[key] = entry

for row in rows:
    for path in row['instancePathsFollowingRefs']:
        put(path_tokens(path),value(row['node']))
# Described controls demonstrate schema binding without making a schema editor.
put(('providers','probe-c4','name'),'C4 isolated sample')
put(('providers','probe-c4','baseUrl'),'http://127.0.0.1:1/v1')
put(('providers','probe-c4','api'),'openai-completions')
put(('providers','probe-c4','models',0,'inputLimits','maxRequestBytes'),4096)
put(('providers','probe-c4','models',0,'inputLimits','images','resize','maxBytes'),1024)
put(('providers','probe-c4','compat','supportsStore'),False)
sample['providers']['probe-c4']['models'][0].setdefault('id','probe-model')

def encode_with_keys(obj):
    buf = []
    ranges = {}
    value_ranges = {}
    length = 0
    def add(text):
        nonlocal length
        buf.append(text); length += len(text)
    def emit(item,path,depth):
        value_start=length
        if isinstance(item,dict):
            add('{')
            if item: add('\n')
            for i,(key,val) in enumerate(item.items()):
                add('  '*(depth+1))
                start=length
                add(json.dumps(key,ensure_ascii=False))
                ranges[path+(key,)]=(start,length)
                add(': ')
                emit(val,path+(key,),depth+1)
                add(',\n' if i<len(item)-1 else '\n')
            if item: add('  '*depth)
            add('}')
        elif isinstance(item,list):
            add('[')
            if item: add('\n')
            for i,val in enumerate(item):
                add('  '*(depth+1)); emit(val,path+(i,),depth+1)
                add(',\n' if i<len(item)-1 else '\n')
            if item: add('  '*depth)
            add(']')
        else: add(json.dumps(item,ensure_ascii=False))
        value_ranges[path]=(value_start,length)
    emit(obj,(),0);add('\n')
    return ''.join(buf),ranges,value_ranges

sample_text,key_ranges,value_ranges=encode_with_keys(sample)
(temp_root/'models.json').write_text(sample_text,encoding='utf8')
log = (OUT/'raw-protocol.jsonl').open('w',encoding='utf8')
wire_lock=threading.Lock()
def record(direction,message):
    with wire_lock:
        log.write(json.dumps({'direction':direction,'monotonic':time.monotonic(),'message':message},ensure_ascii=False)+'\n');log.flush()

env=dict(os.environ)
env.pop('VSCODE_L10N_BUNDLE_LOCATION',None)
proc=subprocess.Popen([str(NODE),str(SERVER),'--stdio'],cwd=temp_root,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
messages=queue.Queue()
stderr_chunks=[]
def read_stdout():
    try:
        while True:
            headers={}
            while True:
                line=proc.stdout.readline()
                if not line: return
                if line in (b'\r\n',b'\n'): break
                key,val=line.decode('ascii').split(':',1);headers[key.lower()]=val.strip()
            raw=proc.stdout.read(int(headers['content-length']))
            message=json.loads(raw)
            record('server-to-client',message);messages.put(message)
    except BaseException as exc: messages.put({'readerError':repr(exc)})
threading.Thread(target=read_stdout,daemon=True).start()
def read_stderr():
    while True:
        data=proc.stderr.read(4096)
        if not data:return
        stderr_chunks.append(data)
threading.Thread(target=read_stderr,daemon=True).start()

next_id=0
denied=[]
schema_requests=[]
def send(message):
    record('client-to-server',message)
    data=json.dumps(message,ensure_ascii=False).encode('utf8')
    proc.stdin.write(f'Content-Length: {len(data)}\r\n\r\n'.encode('ascii')+data);proc.stdin.flush()

def notify(method,params): send({'jsonrpc':'2.0','method':method,'params':params})
def request(method,params):
    global next_id
    next_id+=1;ident=next_id
    send({'jsonrpc':'2.0','id':ident,'method':method,'params':params})
    deadline=time.monotonic()+25
    while True:
        remaining=deadline-time.monotonic()
        if remaining<=0:raise TimeoutError(method)
        msg=messages.get(timeout=remaining)
        if 'readerError' in msg:raise RuntimeError(msg['readerError'])
        if 'method' in msg and 'id' in msg:
            if msg['method']=='vscode/content':
                params=msg.get('params');uri=params[0] if isinstance(params,list) else params
                schema_requests.append(uri)
                if isinstance(uri,str) and uri.lower() in {allowed.lower() for allowed in allowed_schema_uris}:
                    send({'jsonrpc':'2.0','id':msg['id'],'result':schema_raw.decode('utf8')})
                else:
                    denied.append(uri);send({'jsonrpc':'2.0','id':msg['id'],'error':{'code':-32602,'message':'Only the fixed local schema is allowed'}})
            elif msg['method']=='workspace/configuration':
                send({'jsonrpc':'2.0','id':msg['id'],'result':[None for _ in msg['params']['items']]})
            else:
                send({'jsonrpc':'2.0','id':msg['id'],'error':{'code':-32601,'message':'Not supported by isolated replay'}})
        elif msg.get('id')==ident:
            if 'error' in msg:raise RuntimeError(json.dumps(msg['error']))
            return msg.get('result')

def position(text,offset):
    before=text[:offset]
    return {'line':before.count('\n'),'character':len(before.rsplit('\n',1)[-1].encode('utf-16-le'))//2}

def hover_kind(result):
    if result is None:return 'null'
    content=result.get('contents')
    if content in (None,'',[],{}) or (isinstance(content,list) and all(x=='' or x=={} or isinstance(x,dict) and x.get('value')=='' for x in content)):
        return 'empty-contents'
    return 'content'

result_rows=[]
try:
    init=request('initialize',{'processId':os.getpid(),'rootUri':temp_root.as_uri(),'workspaceFolders':None,
        'capabilities':{'textDocument':{'hover':{'contentFormat':['markdown','plaintext']},'completion':{'completionItem':{'documentationFormat':['markdown','plaintext']}}}},
        'initializationOptions':{'handledSchemaProtocols':[],'provideFormatter':False}})
    notify('initialized',{})
    notify('workspace/didChangeConfiguration',{'settings':{'json':{'validate':{'enable':True},'schemas':[]},'http':{'proxy':'','proxyStrictSSL':True}}})
    uri=(temp_root/'models.json').as_uri()
    notify('textDocument/didOpen',{'textDocument':{'uri':uri,'languageId':'json','version':1,'text':sample_text}})
    controls=[]
    for control in [('providers','probe-c4','name'),('providers','probe-c4','models',0,'inputLimits','maxRequestBytes'),('providers','probe-c4','models',0,'inputLimits','images','resize'),('providers','probe-c4','models',0,'cost','input'),('providers','probe-c4','models',0,'promptCache'),('providers','probe-c4','models',0,'samplingParamsByThinkingLevel'),('providers','probe-c4','models',0,'thinkingLevelMap'),('providers','probe-c4','compat'),('providers','probe-c4','compat','supportsStore')]:
        start,end=key_ranges[control]
        h=request('textDocument/hover',{'textDocument':{'uri':uri},'position':position(sample_text,start+2)})
        controls.append({'path':list(control),'hover':h})
    diagnostic=request('textDocument/diagnostic',{'textDocument':{'uri':uri}})
    for row in rows:
        observations=[]
        for path_index,path in enumerate(row['instancePathsFollowingRefs']):
            tokens=path_tokens(path);start,end=key_ranges[tokens]
            h=request('textDocument/hover',{'textDocument':{'uri':uri},'position':position(sample_text,start+2)})
            val_start,val_end=value_ranges[tokens]
            value_offset=val_start+1 if sample_text[val_start]=='"' else val_start
            vc=request('textDocument/completion',{'textDocument':{'uri':uri},'position':position(sample_text,value_offset),'context':{'triggerKind':1}})
            completion_text=sample_text[:start]+'""'+sample_text[end:]
            name=f"completion-{row['index']:02}-{path_index+1}.json"
            file=temp_root/name;file.write_text(completion_text,encoding='utf8');comp_uri=file.as_uri()
            notify('textDocument/didOpen',{'textDocument':{'uri':comp_uri,'languageId':'json','version':1,'text':completion_text}})
            c=request('textDocument/completion',{'textDocument':{'uri':comp_uri},'position':position(completion_text,start+1),'context':{'triggerKind':1}})
            items=c.get('items',[]) if isinstance(c,dict) else c or []
            target=str(tokens[-1])
            matched=[item for item in items if item.get('label','').strip('"')==target]
            observations.append({'instancePath':path,'keyPath':list(tokens),'hover':h,'hoverKind':hover_kind(h),
                'valueCompletionPosition':position(sample_text,value_offset),'valueCompletionResult':vc,
                'completionFixture':name,'completionFixtureSha256':digest(completion_text.encode('utf8')),
                'completionResult':c,'completionTargetItems':matched,
                'completionResolve':'not supported by this installed server; raw -32601 retained in attempt3'})
            notify('textDocument/didClose',{'textDocument':{'uri':comp_uri}})
        result_rows.append({'index':row['index'],'pointer':row['pointer'],'primaryCategory':row['primaryCategory'],'classification':'FACT','observations':observations})
    request('shutdown',None);notify('exit',None)
    proc.wait(timeout=5)
    dump('RESULT.json',{'classification':'FACT','consumer':'installed VS Code JSON language server over stdio; not GUI hover execution',
        'initialize':init,'controls':controls,'fixtureDiagnostic':diagnostic,'rows':result_rows,'schemaRequests':schema_requests,'deniedSchemaRequests':denied,
        'summary':{'rows':len(result_rows),'instancePaths':sum(len(r['observations']) for r in result_rows),
                   'nullHovers':sum(o['hoverKind']=='null' for r in result_rows for o in r['observations']),
                   'emptyContentHovers':sum(o['hoverKind']=='empty-contents' for r in result_rows for o in r['observations']),
                   'contentHovers':sum(o['hoverKind']=='content' for r in result_rows for o in r['observations']),
                   'targetKeyCompletionsFound':sum(bool(o['completionTargetItems']) for r in result_rows for o in r['observations']),
                   'targetKeyCompletionDocumentationPresent':sum(bool(item.get('documentation')) for r in result_rows for o in r['observations'] for item in o['completionTargetItems']),
                   'valueCompletionsWithItems':sum(bool(o['valueCompletionResult'].get('items',[])) for r in result_rows for o in r['observations'])}})
finally:
    if proc.poll() is None:
        proc.kill();proc.wait(timeout=5)
    (OUT/'stderr.txt').write_bytes(b''.join(stderr_chunks));log.close()
    (OUT/'models.json').write_bytes((temp_root/'models.json').read_bytes())
    with zipfile.ZipFile(OUT/'fixtures.zip','w',compression=zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(temp_root.iterdir()):
            if file.is_file():archive.write(file,file.name)
    archive_verified=zipfile.ZipFile(OUT/'fixtures.zip').testzip() is None
    metadata={
        'classification':'FACT','command':[str(NODE),str(SERVER),'--stdio'],'cwd':str(temp_root),
        'nodeVersion':subprocess.check_output([str(NODE),'--version'],text=True).strip(),
        'nodeSha256':digest(NODE.read_bytes()),'serverSha256':digest(SERVER.read_bytes()),'serverBytes':SERVER.stat().st_size,
        'schemaPath':str(SCHEMA),'schemaUri':schema_uri,'schemaSha256':digest(schema_raw),
        'fieldListSha256':digest(FIELDS.read_bytes()),'sampleSha256':digest(sample_text.encode('utf8')),
        'serverExitCode':proc.returncode,'fixtureArchiveValid':archive_verified,
        'installedVersion':json.loads((APP/'package.json').read_text(encoding='utf8')).get('version') if (APP/'package.json').exists() else None,
        'installedCommit':json.loads((APP/'product.json').read_text(encoding='utf8')).get('commit'),
        'productJsonSha256':digest((APP/'product.json').read_bytes()),
        'appPackageJsonSha256':digest((APP/'package.json').read_bytes()),
        'noNetworkByProtocol':'handledSchemaProtocols=[] delegates every schema request to this client; only exact fixed local file URI returns bytes',
        'deniedSchemaRequests':denied,
    }
    assert archive_verified
    intended=temp_root.resolve();system_temp=Path(tempfile.gettempdir()).resolve()
    assert intended.parent==system_temp and intended.name.startswith('pipocket-c4-json-ls-')
    shutil.rmtree(intended)
    metadata['tempDeleted']=not intended.exists();dump('EXECUTION.json',metadata)
    dump('SHA256.json',[{'path':p.name,'bytes':p.stat().st_size,'sha256':digest(p.read_bytes())} for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='SHA256.json'])
print(json.dumps({'rows':len(result_rows),'instancePaths':sum(len(r['observations']) for r in result_rows),'schemaRequests':len(schema_requests),'denied':denied,'tempDeleted':not temp_root.exists()}))
