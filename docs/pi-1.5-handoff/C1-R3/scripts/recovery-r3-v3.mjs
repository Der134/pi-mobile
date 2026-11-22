import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const root=process.env.C1_ROOT, out=path.join(root,'delivery','recovery-r3-v3');fs.mkdirSync(out,{recursive:true});
const load=p=>import(pathToFileURL(path.join(root,'engine150/pi-apk',p)));
const {createAgentSession,SessionManager,SettingsManager,DefaultResourceLoader,ModelRuntime}=await load('dist/index.js');
const {AuthStorage}=await load('dist/core/auth-storage.js');
const {prepareCompaction,estimateProjectedContextTokens}=await load('dist/core/compaction/index.js');
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2));
const {createFauxCore}=await load('node_modules/@earendil-works/pi-ai/dist/index.js');
let active,seed=0;
let usage={prompt_tokens:10,completion_tokens:10,total_tokens:20};
function sse(text,model){return 'data: '+JSON.stringify({id:'c1',object:'chat.completion.chunk',model,choices:[{index:0,delta:{role:'assistant',content:text},finish_reason:null}]})+'\n\ndata: '+JSON.stringify({id:'c1',object:'chat.completion.chunk',model,choices:[{index:0,delta:{},finish_reason:'stop'}],usage})+'\n\ndata: [DONE]\n\n';}
globalThis.fetch=async(input,init={})=>{
 const url=typeof input==='string'?input:input.url??String(input);const body=JSON.parse(init.body??'{}');
 assert(active,'unplanned fetch');assert(/\/chat\/completions$/.test(new URL(url).pathname),'unexpected endpoint '+url);
 const text=JSON.stringify(body.messages);const category=text.includes('## Original Request')?'prefix':text.includes('<conversation>')?'history':'generation';
 const ordinal=active.requests.filter(x=>x.category===category).length+1;
 let status=200,response;
 if(active.requests.length>=6)throw new Error("C1-R3 unexpected request bound");if(active.length&&ordinal===1){response='data: '+JSON.stringify({id:'r3-length',model:body.model,choices:[{index:0,delta:{role:'assistant',tool_calls:[{index:0,id:'truncated-r3',type:'function',function:{name:'read',arguments:JSON.stringify({path:'never-read-r3.txt'})}}]},finish_reason:'length'}],usage:{prompt_tokens:100,completion_tokens:16,total_tokens:116}})+'\n\ndata: [DONE]\n\n';}else if(active.seed) response=sse(('seed-'+(++seed)+' ').repeat(active.seedSize??100),body.model);
 else if(category==='generation' && ordinal===1 && active.error){status=active.error.status;response=JSON.stringify(active.error.body);}
 else response=sse(category+'-C1-R2-OK',body.model);
 const headers=Object.fromEntries(new Headers(init.headers));for(const k of Object.keys(headers))if(/authorization|api.key/i.test(k))headers[k]='FAKE-CREDENTIAL-REDACTED';
 active.requests.push({url,method:init.method,headers,body,category,status,response});
 fs.appendFileSync(path.join(out,active.name+'.transport.jsonl'),JSON.stringify(active.requests.at(-1))+'\n');
 return new Response(response,{status,headers:{'content-type':status===200?'text/event-stream':'application/json'}});
};
async function setup(name,provider,settings,file){
 const dir=path.join(root,'runtime','recovery-r3-v3-'+name);for(const sub of ['agent','cwd','sessions'])fs.mkdirSync(path.join(dir,sub),{recursive:true});
 const runtime=await ModelRuntime.create({credentials:AuthStorage.inMemory({[provider]:{type:'api_key',key:'C1-FAKE-ONLY'}}),modelsPath:null});
 if(provider==='c1-litellm')runtime.registerProvider(provider,{baseUrl:'http://127.0.0.1:1/v1',apiKey:'C1-FAKE-ONLY',api:'openai-completions',models:[{id:'c1-litellm',name:'C1 local LiteLLM protocol fixture',reasoning:false,input:['text'],cost:{input:0,output:0,cacheRead:0,cacheWrite:0},contextWindow:128000,maxTokens:4096}]});
 const model=provider==='c1-litellm'?runtime.getModel(provider,'c1-litellm'):runtime.getModel(provider,'gemini-3.8-flash');assert(model,provider+' model missing');
 const sm=SettingsManager.inMemory(settings);
 const observed=[];
 const observer=pi=>pi.on('session_before_compact',e=>{observed.push({reason:e.reason,willRetry:e.willRetry,preparation:e.preparation,branchEntries:e.branchEntries});if(active.intercept==='cancel')return {cancel:true};if(active.intercept==='replace')return {compaction:{summary:'C1-R2 extension replacement from observed preparation',firstKeptEntryId:e.preparation.firstKeptEntryId,tokensBefore:e.preparation.tokensBefore,details:{fixture:'C1-R2'}}};});
 const loader=new DefaultResourceLoader({cwd:path.join(dir,'cwd'),agentDir:path.join(dir,'agent'),settingsManager:sm,noExtensions:true,noSkills:true,noPromptTemplates:true,noThemes:true,noContextFiles:true,extensionFactories:[observer]});await loader.reload();
 const manager=file?SessionManager.open(file,path.join(dir,'sessions'),path.join(dir,'cwd')):SessionManager.create(path.join(dir,'cwd'),path.join(dir,'sessions'));
 const {session}=await createAgentSession({cwd:path.join(dir,'cwd'),agentDir:path.join(dir,'agent'),modelRuntime:runtime,model,settingsManager:sm,sessionManager:manager,resourceLoader:loader,noTools:false,thinkingLevel:'off'});
 await session.bindExtensions({});
 const events=[];session.subscribe(e=>{if(active.seedAbort&&e.type==='message_end'&&e.message?.role==='toolResult')void session.abort();events.push(e);fs.appendFileSync(path.join(out,name+'.events.jsonl'),JSON.stringify(e)+'\n');});
 return {session,manager,model,observed,events,runtime};
}
const baseSettings={compaction:{enabled:false,reserveTokens:4096,keepRecentTokens:200},retry:{enabled:false,maxRetries:0,baseDelayMs:1},providerRetry:{maxRetries:0},cacheWarming:'off'};

const settings=structuredClone(baseSettings);settings.compaction.keepRecentTokens=1;active={name:'seed',requests:[],length:true,seedAbort:true};const seedSession=await setup('seed','c1-litellm',settings);await seedSession.session.prompt('Read safe local fixture');await seedSession.session.waitForIdle();const file=seedSession.manager.getSessionFile();const source=path.join(out,'actual-length-source.jsonl');fs.copyFileSync(file,source);save('seed',{requests:active.requests,events:seedSession.events,branch:seedSession.manager.getBranch(),model:seedSession.model});assert(seedSession.session.messages.some(m=>m.role==='assistant'&&m.stopReason==='length'));assert(seedSession.session.messages.some(m=>m.role==='toolResult'&&m.toolCallId==='truncated-r3'));const sourceHash=hash(source);seedSession.session.dispose();const input=path.join(out,'resume-copy.jsonl');fs.copyFileSync(source,input);const branchManager=SessionManager.open(input,path.join(out,'forks'));const branchLeaf=branchManager.getEntries().find(e=>e.message?.role==='toolResult'&&e.message.toolCallId==='truncated-r3').id;const branchFile=branchManager.createBranchedSession(branchLeaf);save('branch-source',{branchLeaf,branchFile,sourceHash,branch:branchManager.getBranch()});const seedCount=active.requests.length;settings.compaction.enabled=true;active={name:'resume',requests:[],intercept:'replace'};const t=await setup('resume','c1-litellm',settings,branchFile);const prep=prepareCompaction(t.manager.getBranch(),t.session.settingsManager.getCompactionSettings(t.model));save('frozen',{sourceHash,leaf:t.manager.getLeafId(),settings,model:t.model,preparation:prep,extensions:['session_before_compact replacement'],usage:t.manager.getBranch().filter(e=>e.message?.usage).map(e=>e.message.usage)});await t.session.prompt('continue after resumed length');await t.session.waitForIdle();save('resume',{requests:active.requests,observed:t.observed,events:t.events,messages:t.session.messages});assert.equal(active.requests.length,1);assert(!active.requests[0].body.messages.some(m=>m.tool_call_id==='truncated-r3'||m.tool_calls?.some(c=>c.id==='truncated-r3')));assert.equal(t.session.messages.at(-1).stopReason,'stop');assert.equal(hash(source),sourceHash);save('summary',{seedSends:seedCount,resumeSends:active.requests.length,preparations:t.observed.length,sourceHash,sourceHashAfter:hash(source)});t.session.dispose();