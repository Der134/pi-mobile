import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
import {performance} from 'node:perf_hooks';
import {createHash} from 'node:crypto';

const out=path.dirname(fileURLToPath(import.meta.url)),project=path.resolve(out,'../../../../..');
const work=JSON.parse(fs.readFileSync(path.join(out,'work-root.json'),'utf8')).root;
const engine=path.join(work,'engine/pi-apk');
const {createFixtureServer}=await import(pathToFileURL(path.join(project,'docs/pi-1.5-handoff/C3-R4/final/device-fixture/faux-server.mjs')));
const fixtureServer=createFixtureServer(path.join(work,'rpc-http-fixture-corrected'));
await new Promise(resolve=>fixtureServer.listen(0,'127.0.0.1',resolve));
const port=fixtureServer.address().port;
const extensionOriginal=path.join(project,'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/probe-c1-r2.ts');
const extension=path.join(work,'rpc-probe-corrected.ts');
const original=fs.readFileSync(extensionOriginal,'utf8');
assert.equal(original.split('http://127.0.0.1:18765/v1').length,2);
fs.writeFileSync(extension,original.replace('http://127.0.0.1:18765/v1',`http://127.0.0.1:${port}/v1`));
const env=Object.fromEntries(Object.entries(process.env).filter(([key])=>!/(API_KEY|TOKEN|SECRET|CREDENTIAL)/i.test(key)));
Object.assign(env,{PI_CODING_AGENT_DIR:path.join(work,'rpc-home-corrected'),PI_SKIP_VERSION_CHECK:'1',C1_MULTI_IMAGE:path.join(project,'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/image.png')});
fs.mkdirSync(env.PI_CODING_AGENT_DIR);const cwd=path.join(work,'rpc-workspace-corrected');fs.mkdirSync(cwd);
const redactPath=path.join(work,'rpc-large-corrected-faux-redacted.jsonl');
const redactor=spawn('F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe',['run',path.join(out,'redact_sink.dart'),redactPath],{cwd,env,stdio:['pipe','pipe','pipe']});
let redactorOut='',redactorErrors='';redactor.stdout.on('data',b=>redactorOut+=b);redactor.stderr.on('data',b=>redactorErrors+=b);
const reports=[],sessionReports=[];
let nextId=0;
async function startSession(label){
 const args=[path.join(engine,'dist/cli.js'),'--mode','rpc','--no-session','--no-extensions','--no-skills','--no-prompt-templates','-e',extension,'--provider','probe-c1-r2','--model','c1-r2','--thinking','off'];
 const child=spawn(process.execPath,args,{cwd,env,stdio:['pipe','pipe','pipe']});
 const started=performance.now();let stderrBytes=0,state;
 const pending=new Map();const waiter=new Map();
 child.stderr.on('data',b=>stderrBytes+=b.length);
 const lines=createInterface({input:child.stdout,crlfDelay:Infinity});
 lines.on('line',line=>{
  const e=JSON.parse(line);
  if(e.type==='response'){
   const resolve=pending.get(e.id);if(resolve){pending.delete(e.id);resolve(e);}
  }
  if(!state)return;
  const now=performance.now()-state.start,bytes=Buffer.byteLength(line)+1;
  const metric=state.byType[e.type]??={count:0,bytes:0,maxBytes:0};metric.count++;metric.bytes+=bytes;metric.maxBytes=Math.max(metric.maxBytes,bytes);
  state.totalBytes+=bytes;state.maxFrameBytes=Math.max(state.maxFrameBytes,bytes);
  if(e.type==='message_update'){state.messageUpdates++;state.firstUpdateMs??=now;state.lastUpdateMs=now;}
  if(e.type==='tool_execution_end')state.toolEnds.push({id:e.toolCallId,atMs:now,durationMs:e.durationMs,isError:e.isError});
  if(e.type==='message_end'&&e.message?.role==='assistant')state.hasExpectedFinal ||= e.message.content?.some(c=>c.type==='text'&&c.text==='C1 final '+state.mode)??false;
  if(e.type==='agent_end')state.agentEndMs=now;
  if(e.type==='agent_settled'){state.agentSettledMs=now;waiter.get('settled')?.();}
  if(e.type==='tool_execution_update'){state.toolUpdates++;if(state.mode==='abort')waiter.get('partial')?.();}
  if(label==='baseline'&&state.mode==='large')redactor.stdin.write(line+'\n');
 });
 const command=(type,extra={})=>new Promise((resolve,reject)=>{
  const id='probe-'+(++nextId);pending.set(id,resolve);child.stdin.write(JSON.stringify({id,type,...extra})+'\n');
  const timeout=setTimeout(()=>{pending.delete(id);reject(Error(type+' response timeout'));},90000);
  timeout.unref();
 });
 const wait=(name)=>new Promise((resolve,reject)=>{waiter.set(name,resolve);const timer=setTimeout(()=>reject(Error(name+' timeout')),45000);timer.unref();});
 const ready=await command('get_state');assert.equal(ready.success,true,'RPC ready');
 sessionReports.push({label,pid:child.pid,readyMs:performance.now()-started});
 return{
  async run(mode){
   state={session:label,mode,start:performance.now(),totalBytes:0,maxFrameBytes:0,messageUpdates:0,toolUpdates:0,byType:{},toolEnds:[],hasExpectedFinal:false};
   const settled=wait('settled');
   const partial=mode==='abort'?wait('partial'):null;
   const reply=await command('prompt',{message:'C1R2 '+mode});assert.equal(reply.success,true,'prompt preflight');
   if(mode==='abort'){await partial;const result=await command('abort');assert.equal(result.success,true);}
   await settled;
   if(mode!=='abort')assert.equal(state.hasExpectedFinal,true,'actual RPC final');
   assert.equal(state.toolEnds.length,3,'actual RPC tool ends');
   assert(state.toolUpdates>0,'registered fixture tool actually updated');
   assert.equal(state.toolEnds.filter(x=>x.isError).length,mode==='abort'?3:mode==='error'?1:0,'actual fixture tool errors');
   delete state.start;reports.push(state);state=undefined;
   fs.writeFileSync(path.join(out,'rpc-progress.json'),JSON.stringify({reports,sessionReports},null,2));
  },
  async stop(){
   const closed=new Promise(resolve=>child.once('exit',(code,signal)=>resolve({code,signal})));
   child.kill('SIGTERM');const result=await closed;sessionReports.at(-1).exit=result;sessionReports.at(-1).stderrBytes=stderrBytes;
  }
 };
}
try{
 const baseline=await startSession('baseline');for(const mode of ['success','error','large'])await baseline.run(mode);await baseline.stop();
 const abortSession=await startSession('abort-before-restart');await abortSession.run('abort');await abortSession.stop();
 const afterAbort=await startSession('new-process-after-abort');for(const mode of ['success','error','large'])await afterAbort.run(mode);await afterAbort.stop();
 redactor.stdin.end();
 const redactorExit=await new Promise(resolve=>redactor.once('exit',resolve));assert.equal(redactorExit,0,'redaction sink');
 const redaction=JSON.parse(redactorOut.trim());assert.equal(redaction.redactionTests,3);assert.equal(redactorErrors,'');
 const report={classification:'FACT',scope:'real fixed pi1.5.0 CLI RPC with Node stdout; local fake provider; no App or Android measurement',reports,sessionReports,redaction,redactedFramesPath:redactPath,redactedFramesSha256:createHash('sha256').update(fs.readFileSync(redactPath)).digest('hex'),fixtureChange:'loopback ephemeral port only; original tool logic unchanged'};
 fs.writeFileSync(path.join(out,'rpc-result.json'),JSON.stringify(report,null,2));
 console.log(JSON.stringify({reports:reports.map(r=>({session:r.session,mode:r.mode,messageUpdates:r.messageUpdates,totalBytes:r.totalBytes,maxFrameBytes:r.maxFrameBytes,agentEndMs:r.agentEndMs,agentSettledMs:r.agentSettledMs,toolEnds:r.toolEnds})),redaction,redactedFramesPath:redactPath}));
}finally{
 fixtureServer.closeAllConnections();await new Promise(resolve=>fixtureServer.close(resolve));
}
