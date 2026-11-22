import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {performance} from 'node:perf_hooks';
import {createHash} from 'node:crypto';

const out=path.dirname(new URL(import.meta.url).pathname).replace(/^\/([A-Za-z]:\/)/,'$1');
const work=JSON.parse(fs.readFileSync(path.join(out,'work-root.json'),'utf8')).root;
const project=path.resolve(out,'../../../../..');
const engine=path.join(work,'engine/pi-apk');
const load=relative=>import(pathToFileURL(path.join(engine,relative)));
const {Agent}=await load('node_modules/@earendil-works/pi-agent-core/dist/agent.js');
const {streamSimpleOpenAICompletions}=await load('node_modules/@earendil-works/pi-ai/dist/legacy-api-aliases.js');
const {toJsonEvent}=await load('dist/modes/json-event.js');
const {serializeJsonLine}=await load('dist/modes/rpc/jsonl.js');
const fixturePath=path.join(project,'docs/pi-1.5-handoff/C3-R4/final/device-fixture/faux-server.mjs');
const {createFixtureServer}=await import(pathToFileURL(fixturePath));
const log=path.join(work,'http-fixture');
const server=createFixtureServer(log);
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const port=server.address().port;
const nativeFetch=globalThis.fetch;let fetchCalls=0;
globalThis.fetch=(url,options)=>{
 const target=new URL(String(url));
 assert.equal(target.origin,`http://127.0.0.1:${port}`,'unexpected network target');
 fetchCalls++;return nativeFetch(url,options);
};
process.env.C1_MULTI_IMAGE=path.join(project,'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/image.png');
const extensionPath=path.join(project,'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/probe-c1-r2.ts');
const {default:extension}=await import(pathToFileURL(extensionPath));
let tool;
extension({registerProvider(){},registerTool(value){tool=value;}});
assert(tool);
const model={id:'c1-r2',name:'C1 local reproduction',api:'openai-completions',provider:'probe-c1-r2',baseUrl:`http://127.0.0.1:${port}/v1`,reasoning:false,input:['text','image'],cost:{input:0,output:0,cacheRead:0,cacheWrite:0},contextWindow:128000,maxTokens:4096};
const agent=new Agent({initialState:{systemPrompt:'Use the requested isolated fixture tool.',model,tools:[tool]},streamFn:(m,c,o)=>streamSimpleOpenAICompletions(m,c,{...o,apiKey:'FAKE-LOCAL-ONLY'})});
const reports=[];
let state;
agent.subscribe(event=>{
 const now=performance.now()-state.started;
 const raw=JSON.stringify(event),wire=serializeJsonLine(toJsonEvent(event));
 const rawBytes=Buffer.byteLength(raw),wireBytes=Buffer.byteLength(wire);
 state.rawBytes+=rawBytes;state.wireBytes+=wireBytes;state.maxWireBytes=Math.max(state.maxWireBytes,wireBytes);
 state.rawByType[event.type]??={count:0,bytes:0,maxBytes:0};
 state.wireByType[event.type]??={count:0,bytes:0,maxBytes:0};
 for(const [target,bytes] of [[state.rawByType[event.type],rawBytes],[state.wireByType[event.type],wireBytes]]){target.count++;target.bytes+=bytes;target.maxBytes=Math.max(target.maxBytes,bytes);}
 state.lastEventMs=now;
 if(event.type==='message_update'){
  state.firstUpdateMs??=now;state.lastUpdateMs=now;
  const kind=event.assistantMessageEvent?.type??'unknown';
  state.updateKinds[kind]=(state.updateKinds[kind]??0)+1;
 }
 if(event.type==='tool_execution_end')state.toolEnds.push({id:event.toolCallId,isError:event.isError,atMs:now,durationMs:event.durationMs});
 if(event.type==='agent_end')state.agentEndMs=now;
});
try{
 for(const mode of ['success','error','large']){
  state={mode,started:performance.now(),rawBytes:0,wireBytes:0,maxWireBytes:0,rawByType:{},wireByType:{},updateKinds:{},toolEnds:[]};
  await agent.prompt('C1R2 '+mode);
  const final=agent.state.messages.at(-1);
  assert.equal(final.role,'assistant');assert(final.content.some(x=>x.type==='text'&&x.text==='C1 final '+mode));
  assert.equal(state.toolEnds.length,3);
  delete state.started;state.finalMatches=true;reports.push(state);
 }
 const original=fs.readFileSync(path.join(log,'requests.jsonl'),'utf8').trim().split('\n').map(JSON.parse);
 const requests=original.map(row=>({serial:row.serial,mode:row.mode,followup:row.followup,bodyBytes:Buffer.byteLength(JSON.stringify(row.body)),responseBytes:Buffer.byteLength(row.response)}));
 const sourceHashes=Object.fromEntries([fixturePath,extensionPath,path.join(engine,'dist/modes/json-event.js'),path.join(engine,'dist/modes/rpc/jsonl.js')].map(p=>[p,createHash('sha256').update(fs.readFileSync(p)).digest('hex')]));
 const result={classification:'FACT',scope:'Windows Node actual pi1.5.0 Agent/provider and exact RPC event projection; no App/device inference',node:process.version,sourceHashes,reports,requests,fetchCalls,paidRequests:0};
 fs.writeFileSync(path.join(out,'agent-result.json'),JSON.stringify(result,null,2));
 console.log(JSON.stringify({reports:reports.map(r=>({mode:r.mode,rawBytes:r.rawBytes,wireBytes:r.wireBytes,maxWireBytes:r.maxWireBytes,messageUpdates:r.rawByType.message_update.count,agentEndMs:r.agentEndMs,toolEnds:r.toolEnds})),fetchCalls}));
}finally{
 server.closeAllConnections();await new Promise(resolve=>server.close(resolve));
}
