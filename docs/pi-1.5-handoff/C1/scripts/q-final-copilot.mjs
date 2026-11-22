import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const root=process.env.C1_ROOT, out=path.join(root,'delivery','q-final-copilot');fs.mkdirSync(out,{recursive:true});
const load=p=>import(pathToFileURL(path.join(root,'engine150/pi-apk',p)));
const {createAgentSession,SessionManager,SettingsManager,DefaultResourceLoader,ModelRuntime}=await load('dist/index.js');
const {AuthStorage}=await load('dist/core/auth-storage.js');
const {prepareCompaction,estimateProjectedContextTokens}=await load('dist/core/compaction/index.js');
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2));
const {createFauxCore}=await load('node_modules/@earendil-works/pi-ai/dist/index.js');
let active,seed=0;
const usage={prompt_tokens:100,completion_tokens:20,total_tokens:120};
function sse(text,model){return 'data: '+JSON.stringify({id:'c1',object:'chat.completion.chunk',model,choices:[{index:0,delta:{role:'assistant',content:text},finish_reason:null}]})+'\n\ndata: '+JSON.stringify({id:'c1',object:'chat.completion.chunk',model,choices:[{index:0,delta:{},finish_reason:'stop'}],usage})+'\n\ndata: [DONE]\n\n';}
globalThis.fetch=async(input,init={})=>{
 const url=typeof input==='string'?input:input.url??String(input);const body=JSON.parse(init.body??'{}');
 assert(active,'unplanned fetch');assert(/\/chat\/completions$/.test(new URL(url).pathname),'unexpected endpoint '+url);
 const text=JSON.stringify(body.messages);const category=text.includes('## Original Request')?'prefix':text.includes('<conversation>')?'history':'generation';
 const ordinal=active.requests.filter(x=>x.category===category).length+1;
 let status=200,response;
 if(active.seed) response=sse(('seed-'+(++seed)+' ').repeat(active.seedSize??100),body.model);
 else if(category==='generation' && ordinal===1 && active.error){status=active.error.status;response=JSON.stringify(active.error.body);}
 else response=sse(category+'-C1-OK',body.model);
 const headers=Object.fromEntries(new Headers(init.headers));for(const k of Object.keys(headers))if(/authorization|api.key/i.test(k))headers[k]='FAKE-CREDENTIAL-REDACTED';
 active.requests.push({url,method:init.method,headers,body,category,status,response,callStack:new Error('C1 transport capture').stack});
 fs.appendFileSync(path.join(out,active.name+'.transport.jsonl'),JSON.stringify(active.requests.at(-1))+'\n');
 return new Response(response,{status,headers:{'content-type':status===200?'text/event-stream':'application/json'}});
};
async function setup(name,provider,settings,file){
 const dir=path.join(root,'runtime','q-final-copilot-'+name);for(const sub of ['agent','cwd','sessions'])fs.mkdirSync(path.join(dir,sub),{recursive:true});
 const runtime=await ModelRuntime.create({credentials:AuthStorage.inMemory({[provider]:{type:'oauth',access:'C1-FAKE-COPILOT-ACCESS',refresh:'C1-FAKE-REFRESH',expires:Date.now()+86400000,availableModelIds:['gemini-3.8-flash']}}),modelsPath:null});
 if(provider==='c1-litellm')runtime.registerProvider(provider,{baseUrl:'http://127.0.0.1:1/v1',apiKey:'C1-FAKE-ONLY',api:'openai-completions',models:[{id:'c1-litellm',name:'C1 local LiteLLM protocol fixture',reasoning:false,input:['text'],cost:{input:0,output:0,cacheRead:0,cacheWrite:0},contextWindow:128000,maxTokens:4096}]});
 const model=provider==='c1-litellm'?runtime.getModel(provider,'c1-litellm'):runtime.getModel(provider,'gemini-3.8-flash');assert(model,provider+' model missing');
 const sm=SettingsManager.inMemory(settings);
 const observed=[];
 const observer=pi=>pi.on('session_before_compact',e=>{observed.push({reason:e.reason,willRetry:e.willRetry,preparation:e.preparation,branchEntries:e.branchEntries});});
 const loader=new DefaultResourceLoader({cwd:path.join(dir,'cwd'),agentDir:path.join(dir,'agent'),settingsManager:sm,noExtensions:true,noSkills:true,noPromptTemplates:true,noThemes:true,noContextFiles:true,extensionFactories:[observer]});await loader.reload();
 const manager=file?SessionManager.open(file,path.join(dir,'sessions'),path.join(dir,'cwd')):SessionManager.create(path.join(dir,'cwd'),path.join(dir,'sessions'));
 const {session}=await createAgentSession({cwd:path.join(dir,'cwd'),agentDir:path.join(dir,'agent'),modelRuntime:runtime,model,settingsManager:sm,sessionManager:manager,resourceLoader:loader,noTools:'all',thinkingLevel:'off'});
 await session.bindExtensions({});
 const events=[];session.subscribe(e=>{events.push(e);fs.appendFileSync(path.join(out,name+'.events.jsonl'),JSON.stringify(e)+'\n');});
 return {session,manager,model,observed,events,runtime};
}
const baseSettings={compaction:{enabled:false,reserveTokens:4096,keepRecentTokens:200},retry:{enabled:false,maxRetries:0,baseDelayMs:1},providerRetry:{maxRetries:0},cacheWarming:'off'};
const results=[];
for(const provider of ['github-copilot']){
 active={name:'seed-'+provider,seed:true,requests:[]};
 const s=await setup(active.name,provider,baseSettings);
 await s.session.prompt('Seed first turn C1');await s.session.waitForIdle();
 active.seedSize=300;await s.session.prompt('Seed second turn C1');await s.session.waitForIdle();
 const fixture=path.join(out,'seed-'+provider+'.jsonl');fs.copyFileSync(s.manager.getSessionFile(),fixture);s.session.dispose();
 save('seed-'+provider,{sha256:hash(fixture),model:s.model,requests:active.requests,events:s.events,source:'Generated by actual createAgentSession.prompt; no user session accessed'});
 for(const split of [false,true]){
  const name=provider+(split?'-split':'-single');const input=path.join(out,name+'.input.jsonl');fs.copyFileSync(fixture,input);
  const settings={...baseSettings,compaction:{enabled:true,reserveTokens:4096,keepRecentTokens:split?200:1}};
  const sourceManager=SessionManager.open(input);
  const preInput=path.join(out,name+'.preflight-input.jsonl');fs.copyFileSync(fixture,preInput);
  const pre=await setup(name+'-preflight',provider,baseSettings,preInput);
  const error=provider==='github-copilot'?{status:413,body:{error:{message:'failed to parse request',type:'invalid_request_error'}}}:{status:400,body:{error:{message:'litellm.ContextWindowExceededError: context window exceeded',type:'context_length_exceeded'}}};
  active={name:name+'-preflight',requests:[],error};await pre.session.prompt('W0-REQUEST');await pre.session.waitForIdle();
  const failure=pre.session.messages.at(-1);assert.equal(failure.stopReason,'error');
  pre.session._omitRecoveryAttempt(failure); // Execute the engine's own recovery projection, do not reimplement it.
  const branch=pre.manager.getBranch();save(name+'.preflight',{branch,requests:active.requests,events:pre.events});
  let prepared;for(let k=1;k<=4000;k++){const p=prepareCompaction(branch,{...settings.compaction,keepRecentTokens:k});if(p&&p.isSplitTurn===split&&p.messagesToSummarize.length>0&&(split?p.turnPrefixMessages.length>0:p.turnPrefixMessages.length===0)){settings.compaction.keepRecentTokens=k;prepared=p;break;}}
  assert(prepared,'no matching preparation');pre.session.dispose();
  const t=await setup(name,provider,settings,input);
  const streamCalls=[];const originalStream=t.session.agent.streamFunction;t.session.agent.streamFunction=(...args)=>{const record={model:args[0],context:args[1],options:{...args[2],apiKey:args[2]?.apiKey?'FAKE-CREDENTIAL-REDACTED':undefined,signal:undefined},entryStack:new Error('C1 actual stream invocation').stack};streamCalls.push(record);fs.appendFileSync(path.join(out,name+'.stream-entries.jsonl'),JSON.stringify(record)+'\n');return originalStream(...args);};
  const beforeEstimate=estimateProjectedContextTokens(t.manager.buildSessionProjection(),t.manager.getBranch());const frozen={authPath:'AuthStorage.inMemory oauth -> githubCopilotOAuth.toAuth -> real provider adapter; nonexpired fake access, no refresh/login',beforeEstimate,inputSha256:hash(input),sourceSha256:hash(fixture),leaf:t.manager.getLeafId(),model:t.model,settings,extensions:['C1 read-only session_before_compact observer'],preparation:prepared,usage,responsePlan:{error,success:sse('C1-OK',t.model.id)},expected:split?{generation:2,history:1,prefix:1}:{generation:2,history:1,prefix:0}};
  frozen.responseSequence=[{category:'generation',status:error.status,response:JSON.stringify(error.body)},{category:'history',status:200,response:sse('history-C1-OK',t.model.id)},...(split?[{category:'prefix',status:200,response:sse('prefix-C1-OK',t.model.id)}]:[]),{category:'generation',status:200,response:sse('generation-C1-OK',t.model.id)}];delete frozen.responsePlan;frozen.preflightExcludedFromMainCount={seedModelRequests:2,projectionFailureProbeRequests:1,explanation:'Explicit preparatory calls; separately retained, never omitted from total experiment accounting'};save(name+'.frozen',frozen);
  active={name,requests:[],error:provider==='github-copilot'?{status:413,body:{error:{message:'failed to parse request',type:'invalid_request_error'}}}:{status:400,body:{error:{message:'litellm.ContextWindowExceededError: context window exceeded',type:'context_length_exceeded'}}}};
  await t.session.prompt('W0-REQUEST');await t.session.waitForIdle();
  const counts=Object.fromEntries(['generation','history','prefix'].map(k=>[k,active.requests.filter(r=>r.category===k).length]));
  const afterEstimate=estimateProjectedContextTokens(t.manager.buildSessionProjection(),t.manager.getBranch());const final={name,counts,afterEstimate,streamCalls,prepared,actualPreparations:t.observed,events:t.events,requests:active.requests,finalMessages:t.session.messages,sourceHashAfter:hash(fixture),inputHashAfter:hash(input)};
  save(name+'.result',final);t.session.dispose();assert.deepEqual(counts,frozen.expected);assert.deepEqual(active.requests.map(({category,status,response})=>({category,status,response})),frozen.responseSequence);assert(beforeEstimate.tokens<t.model.contextWindow-settings.compaction.reserveTokens);assert(afterEstimate.tokens<t.model.contextWindow-settings.compaction.reserveTokens);assert.equal(t.events.filter(e=>e.type.includes('retry')).length,0);assert.deepEqual(t.events.filter(e=>e.type==='compaction_start').map(e=>e.reason),['overflow']);assert.equal(t.observed.length,1);assert.equal(t.observed[0].preparation.isSplitTurn,split);assert.equal(t.observed[0].preparation.messagesToSummarize.length,prepared.messagesToSummarize.length);assert.equal(t.observed[0].preparation.turnPrefixMessages.length,prepared.turnPrefixMessages.length);results.push({name,counts,pre:prepared&&{split:prepared.isSplitTurn,h:prepared.messagesToSummarize.length,p:prepared.turnPrefixMessages.length},actual:t.observed.map(x=>({split:x.preparation.isSplitTurn,h:x.preparation.messagesToSummarize.length,p:x.preparation.turnPrefixMessages.length})),stop:final.finalMessages.at(-1)?.stopReason});console.log(JSON.stringify(results.at(-1)));
 }
}
save('summary',results);
