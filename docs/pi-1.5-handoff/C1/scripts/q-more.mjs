import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const root=process.env.C1_ROOT, out=path.join(root,'delivery','q-more');fs.mkdirSync(out,{recursive:true});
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
 active.requests.push({url,method:init.method,headers,body,category,status,response});
 fs.appendFileSync(path.join(out,active.name+'.transport.jsonl'),JSON.stringify(active.requests.at(-1))+'\n');
 return new Response(response,{status,headers:{'content-type':status===200?'text/event-stream':'application/json'}});
};
async function setup(name,provider,settings,file){
 const dir=path.join(root,'runtime','q-more-'+name);for(const sub of ['agent','cwd','sessions'])fs.mkdirSync(path.join(dir,sub),{recursive:true});
 const runtime=await ModelRuntime.create({credentials:AuthStorage.inMemory({[provider]:{type:'api_key',key:'C1-FAKE-ONLY'}}),modelsPath:null});
 if(provider==='c1-litellm')runtime.registerProvider(provider,{baseUrl:'http://127.0.0.1:1/v1',apiKey:'C1-FAKE-ONLY',api:'openai-completions',models:[{id:'c1-litellm',name:'C1 local LiteLLM protocol fixture',reasoning:false,input:['text'],cost:{input:0,output:0,cacheRead:0,cacheWrite:0},contextWindow:128000,maxTokens:4096}]});
 const model=provider==='c1-litellm'?runtime.getModel(provider,'c1-litellm'):runtime.getModel(provider,provider==='zai'?'glm-4.7':'gemini-3.8-flash');assert(model,provider+' model missing');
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

const results=[];
const rt=await ModelRuntime.create({credentials:AuthStorage.inMemory({opencode:{type:'api_key',key:'C1-FAKE'}}),modelsPath:null});
const model=rt.getModel('opencode','deepseek-v4.1-flash');assert(model);active={name:'q-cache',requests:[]};
const cached=await rt.complete(model,{messages:[{role:'user',content:'W0-REQUEST',timestamp:Date.now()}]},{cacheRetention:'long',sessionId:'w0-cache',apiKey:'C1-FAKE',maxRetries:0});
save('q-cache',{model,result:cached,requests:active.requests});assert.equal(active.requests.length,1);assert(!('prompt_cache_retention' in active.requests[0].body));results.push({name:'q-cache',requests:1,stop:cached.stopReason});
for(const spec of [{name:'q-1308',provider:'zai',status:429,body:{error:{code:'1308',message:'concurrency limit exceeded'}},expected:1},{name:'q-503',provider:'zai',status:503,body:{error:{message:'upstream service unavailable'}},expected:2},{name:'q-numeric-id',provider:'c1-litellm',status:400,body:{error:{message:'invalid request req_011CU503xyz'}},expected:1},{name:'q-gateway',provider:'c1-litellm',status:502,body:{error:{type:'upstream_error',message:'upstream_error gateway failure'}},expected:2}]){
 const settings={compaction:{enabled:false},retry:{enabled:true,maxRetries:1,baseDelayMs:1},providerRetry:{maxRetries:0},cacheWarming:'off'};
 active={name:spec.name,requests:[],error:{status:spec.status,body:spec.body}};const s=await setup(spec.name,spec.provider,settings);await s.session.prompt('W0-REQUEST');await s.session.waitForIdle();
 save(spec.name,{spec,model:s.model,settings,requests:active.requests,events:s.events,messages:s.session.messages});results.push({name:spec.name,requests:active.requests.length,stop:s.session.messages.at(-1)?.stopReason});s.session.dispose();assert.equal(active.requests.length,spec.expected);console.log(JSON.stringify(results.at(-1)));
}save('summary',results);
