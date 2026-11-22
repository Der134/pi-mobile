import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const root=process.env.C1_ROOT, out=path.join(root,'delivery','instructions-r3');fs.mkdirSync(out,{recursive:true});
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
 if(active.seed) response=sse(('seed-'+(++seed)+' ').repeat(active.seedSize??100),body.model);
 else if(category==='generation' && ordinal===1 && active.error){status=active.error.status;response=JSON.stringify(active.error.body);}
 else response=sse(category+'-C1-R2-OK',body.model);
 const headers=Object.fromEntries(new Headers(init.headers));for(const k of Object.keys(headers))if(/authorization|api.key/i.test(k))headers[k]='FAKE-CREDENTIAL-REDACTED';
 active.requests.push({url,method:init.method,headers,body,category,status,response});
 fs.appendFileSync(path.join(out,active.name+'.transport.jsonl'),JSON.stringify(active.requests.at(-1))+'\n');
 return new Response(response,{status,headers:{'content-type':status===200?'text/event-stream':'application/json'}});
};
async function setup(name,provider,settings,file){
 const dir=path.join(root,'runtime','instructions-r3-'+name);for(const sub of ['agent','cwd','sessions'])fs.mkdirSync(path.join(dir,sub),{recursive:true});
 const runtime=await ModelRuntime.create({credentials:AuthStorage.inMemory({[provider]:{type:'api_key',key:'C1-FAKE-ONLY'}}),modelsPath:null});
 if(provider==='c1-litellm')runtime.registerProvider(provider,{baseUrl:'http://127.0.0.1:1/v1',apiKey:'C1-FAKE-ONLY',api:'openai-completions',models:[{id:'c1-litellm',name:'C1 local LiteLLM protocol fixture',reasoning:false,input:['text'],cost:{input:0,output:0,cacheRead:0,cacheWrite:0},contextWindow:128000,maxTokens:4096}]});
 const model=provider==='c1-litellm'?runtime.getModel(provider,'c1-litellm'):runtime.getModel(provider,'gemini-3.8-flash');assert(model,provider+' model missing');
 const sm=SettingsManager.inMemory(settings);
 const observed=[];
 const observer=pi=>pi.on('session_before_compact',e=>{observed.push({reason:e.reason,willRetry:e.willRetry,preparation:e.preparation,branchEntries:e.branchEntries});if(active.intercept==='cancel')return {cancel:true};if(active.intercept==='replace')return {compaction:{summary:'C1-R2 extension replacement from observed preparation',firstKeptEntryId:e.preparation.firstKeptEntryId,tokensBefore:e.preparation.tokensBefore,details:{fixture:'C1-R2'}}};});
 const loader=new DefaultResourceLoader({cwd:path.join(dir,'cwd'),agentDir:path.join(dir,'agent'),settingsManager:sm,noExtensions:true,noSkills:true,noPromptTemplates:true,noThemes:true,noContextFiles:true,extensionFactories:[observer]});await loader.reload();
 const manager=file?SessionManager.open(file,path.join(dir,'sessions'),path.join(dir,'cwd')):SessionManager.create(path.join(dir,'cwd'),path.join(dir,'sessions'));
 const {session}=await createAgentSession({cwd:path.join(dir,'cwd'),agentDir:path.join(dir,'agent'),modelRuntime:runtime,model,settingsManager:sm,sessionManager:manager,resourceLoader:loader,noTools:'all',thinkingLevel:'off'});
 await session.bindExtensions({});
 const events=[];session.subscribe(e=>{events.push(e);fs.appendFileSync(path.join(out,name+'.events.jsonl'),JSON.stringify(e)+'\n');});
 return {session,manager,model,observed,events,runtime};
}
const baseSettings={compaction:{enabled:false,reserveTokens:4096,keepRecentTokens:200},retry:{enabled:false,maxRetries:0,baseDelayMs:1},providerRetry:{maxRetries:0},cacheWarming:'off'};

const source=path.resolve('F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1/q-v3/seed-c1-litellm.jsonl');const sourceHash=hash(source);fs.copyFileSync(source,path.join(out,'source-readonly.jsonl'));const results=[];for(const mode of ['multi-turn','single-turn']){let input;if(mode==='multi-turn'){input=path.join(out,mode+'.input.jsonl');fs.copyFileSync(source,input);}const settings=structuredClone(baseSettings);settings.compaction.keepRecentTokens=1;active={name:mode+'-seed',seed:true,seedSize:1000,requests:[]};const t=await setup(mode,'c1-litellm',settings,input);if(mode==='single-turn'){await t.session.prompt('C1-R3 real one-turn input');await t.session.waitForIdle();input=t.manager.getSessionFile();}const snapshot=path.join(out,mode+'.source.jsonl');fs.copyFileSync(input,snapshot);const preparation=prepareCompaction(t.manager.getBranch(),settings.compaction);assert(preparation.isSplitTurn);assert(preparation.turnPrefixMessages.length>0);if(mode==='single-turn')assert.equal(preparation.messagesToSummarize.length,0);const instruction='C1-R3 KEEP_SENTINEL_739 and preserve Chinese 专项';save(mode+'.frozen',{source,sourceHash,sessionSourceSha256:hash(snapshot),leaf:t.manager.getLeafId(),model:t.model,settings,usage:t.manager.getBranch().filter(e=>e.message?.usage).map(e=>e.message.usage),extensions:['read-only session_before_compact observer'],preparation,instruction,responseSequence:'history/prefix-C1-R2-OK; usage10/10/20'});active={name:mode,requests:[]};usage={prompt_tokens:10,completion_tokens:10,total_tokens:20};await t.session.compact(instruction);const counts=Object.fromEntries(['generation','history','prefix'].map(k=>[k,active.requests.filter(r=>r.category===k).length]));save(mode+'.result',{counts,requests:active.requests,observed:t.observed,branch:t.manager.getBranch()});assert.equal(counts.generation,0);assert.equal(counts.prefix,1);assert.equal(counts.history,preparation.messagesToSummarize.length?1:0);for(const request of active.requests)assert(JSON.stringify(request.body).includes(instruction));assert.equal(hash(source),sourceHash);results.push({mode,counts,preparations:t.observed.length});t.session.dispose();}save('summary',results);