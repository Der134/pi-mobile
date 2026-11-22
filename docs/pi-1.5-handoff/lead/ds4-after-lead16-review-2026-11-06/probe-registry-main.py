from pathlib import Path
import concurrent.futures
import hashlib
import json
import os
import subprocess

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
engine=work/'root/runtime/pi-apk'
case=work/'registry-main'
for name in ['agent','home','cwd']:(case/name).mkdir(parents=True,exist_ok=True)
fix=project/'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16/checks/fixtures/schema-registry'
groups=json.loads((fix/'vocabulary.json').read_text(encoding='utf-8'))
schema=groups[0]['schema']
sample=next(t for t in groups[0]['tests'] if 'invalid number' in t['description'])
meta=json.loads((fix/'metaschema-no-validation.json').read_text(encoding='utf-8'))
registry={meta['$id']:meta}
parameters={'type':'object','properties':{'value':{'$id':'https://leader.test/vocabulary-resource',**schema}},'required':['value']}
arguments={'value':sample['data']}
faux=(engine/'node_modules/@earendil-works/pi-ai/dist/providers/faux.js').as_uri()
result=case/'execution-count.json'
fixture=case/'probe-registry.mjs'
fixture.write_text('''import fs from 'node:fs';
import {fauxProvider,fauxAssistantMessage,fauxToolCall} from '''+json.dumps(faux)+''';
export default function(pi){
 const faux=fauxProvider({tokenSize:{min:256,max:256}}), model=faux.getModel();
 let executions=0;
 faux.setResponses([fauxAssistantMessage([fauxToolCall('probe_registry', '''+json.dumps(arguments)+''', {id:'registry-call'})],{stopReason:'toolUse'}),fauxAssistantMessage('REGISTRY-PROBE-DONE')]);
 pi.registerProvider('leader-local',{api:model.api,baseUrl:model.baseUrl,apiKey:'probe-local-only',models:[model],streamSimple:(_model,context,options)=>faux.provider.streamSimple(model,context,options)});
 pi.registerTool({name:'probe_registry',label:'registry probe',description:'Owned local registry boundary probe',parameters:'''+json.dumps(parameters)+''', schemas:'''+json.dumps(registry)+''',execute:async()=>{executions++;return {content:[{type:'text',text:'SHOULD-EXECUTE-WHEN-REGISTRY-REACHES-VALIDATOR'}]};}});
 pi.on('agent_end',()=>fs.writeFileSync('''+json.dumps(str(result))+''',JSON.stringify({executions,calls:faux.state.callCount})));
}
''',encoding='utf-8')
(out/'probe-registry-fixture.mjs').write_bytes(fixture.read_bytes())
cli=engine/'dist/bundle/cli.js'
argv=['D:/Programs/nodejs/node.exe',str(cli),'--mode','rpc','--offline','--no-session','--no-extensions','--no-skills','--no-prompt-templates','--no-themes','--no-mcp','--no-approve','-e',str(fixture),'--provider','leader-local','--model','faux-1','--tools','probe_registry']
env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ['API_KEY','TOKEN','SECRET','CREDENTIAL','PROXY']) and not k.startswith(('PI_','PIPOCKET_'))}
env.update(PI_CODING_AGENT_DIR=str(case/'agent'),HOME=str(case/'home'),USERPROFILE=str(case/'home'),PI_OFFLINE='1',PI_SKIP_VERSION_CHECK='1')
pool=concurrent.futures.ThreadPoolExecutor(max_workers=2)
p=subprocess.Popen(argv,cwd=case/'cwd',env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8')
lines=[]
try:
    p.stdin.write(json.dumps({'id':'registry','type':'prompt','message':'Run the local registry counterexample.'})+'\n');p.stdin.flush()
    while True:
        line=pool.submit(p.stdout.readline).result(timeout=45)
        if not line:break
        lines.append(json.loads(line))
        if lines[-1].get('type')=='agent_end':break
    p.stdin.close();p.wait(timeout=15)
    stderr=p.stderr.read()
finally:
    if p.poll() is None:p.kill();p.wait()
    pool.shutdown(wait=True)
(out/'REGISTRY-MAIN.stdout.jsonl').write_text('\n'.join(json.dumps(l) for l in lines)+'\n',encoding='utf-8')
(out/'REGISTRY-MAIN.stderr').write_text(stderr,encoding='utf-8')
state=json.loads(result.read_text(encoding='utf-8'))
ends=[l for l in lines if l.get('type')=='tool_execution_end']
assert sample['valid'] is True and len(ends)==1
assert p.returncode==0 and state=={'executions':0,'calls':2} and ends[0]['isError'] is True
assert 'expected >= 10' in json.dumps(ends[0])
record={'argv':argv,'cliSha256':hashlib.sha256(cli.read_bytes()).hexdigest(),'fixtureSha256':hashlib.sha256(fixture.read_bytes()).hexdigest(),'exit':p.returncode,'originalCaseId':3,'originalExpectedValid':True,'adaptation':'Original schema/data nested under object.value to match tool arguments; added explicit per-tool schemas metadata','observed':state,'actualToolEnd':ends[0],'featurePassed':False,'redReproduced':True,'scope':'Actual bundled CLI, extension registration, tool wrapper and actual validator. Existing unsupported schemas metadata does not reach consumer; no product patch, paid provider or device action.'}
(out/'REGISTRY-MAIN-RED.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps({'redReproduced':True,'executions':state['executions'],'toolError':ends[0]['isError'],'fauxCalls':state['calls']}))
