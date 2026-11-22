import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const root=process.env.C1_ROOT, out=path.join(root,'delivery','exec-r2');fs.mkdirSync(out,{recursive:true});
const load=p=>import(pathToFileURL(path.join(root,'engine150/pi-apk',p)));
const {createAgentSession,SessionManager,SettingsManager,DefaultResourceLoader,ModelRuntime}=await load('dist/index.js');
const {AuthStorage}=await load('dist/core/auth-storage.js');
const {prepareCompaction,estimateProjectedContextTokens}=await load('dist/core/compaction/index.js');
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2));
const {createFauxCore}=await load('node_modules/@earendil-works/pi-ai/dist/index.js');
let active,seed=0,extensionApi;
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
 const dir=path.join(root,'runtime','exec-r2-'+name);for(const sub of ['agent','cwd','sessions'])fs.mkdirSync(path.join(dir,sub),{recursive:true});
 const runtime=await ModelRuntime.create({credentials:AuthStorage.inMemory({[provider]:{type:'api_key',key:'C1-FAKE-ONLY'}}),modelsPath:null});
 if(provider==='c1-litellm')runtime.registerProvider(provider,{baseUrl:'http://127.0.0.1:1/v1',apiKey:'C1-FAKE-ONLY',api:'openai-completions',models:[{id:'c1-litellm',name:'C1 local LiteLLM protocol fixture',reasoning:false,input:['text'],cost:{input:0,output:0,cacheRead:0,cacheWrite:0},contextWindow:128000,maxTokens:4096}]});
 const model=provider==='c1-litellm'?runtime.getModel(provider,'c1-litellm'):runtime.getModel(provider,'gemini-3.8-flash');assert(model,provider+' model missing');
 const sm=SettingsManager.inMemory(settings);
 const observed=[];
 const observer=pi=>{extensionApi=pi;return pi.on('session_before_compact',e=>{observed.push({reason:e.reason,willRetry:e.willRetry,preparation:e.preparation,branchEntries:e.branchEntries});if(active.intercept==='cancel')return {cancel:true};if(active.intercept==='replace')return {compaction:{summary:'C1-R2 extension replacement from observed preparation',firstKeptEntryId:e.preparation.firstKeptEntryId,tokensBefore:e.preparation.tokensBefore,details:{fixture:'C1-R2'}}};});};
 const loader=new DefaultResourceLoader({cwd:path.join(dir,'cwd'),agentDir:path.join(dir,'agent'),settingsManager:sm,noExtensions:true,noSkills:true,noPromptTemplates:true,noThemes:true,noContextFiles:true,extensionFactories:[observer]});await loader.reload();
 const manager=file?SessionManager.open(file,path.join(dir,'sessions'),path.join(dir,'cwd')):SessionManager.create(path.join(dir,'cwd'),path.join(dir,'sessions'));
 const {session}=await createAgentSession({cwd:path.join(dir,'cwd'),agentDir:path.join(dir,'agent'),modelRuntime:runtime,model,settingsManager:sm,sessionManager:manager,resourceLoader:loader,noTools:'all',thinkingLevel:'off'});
 await session.bindExtensions({});
 const events=[];session.subscribe(e=>{events.push(e);fs.appendFileSync(path.join(out,name+'.events.jsonl'),JSON.stringify(e)+'\n');});
 return {session,manager,model,observed,events,runtime};
}
const baseSettings={compaction:{enabled:false,reserveTokens:4096,keepRecentTokens:200},retry:{enabled:false,maxRetries:0,baseDelayMs:1},providerRetry:{maxRetries:0},cacheWarming:'off'};


const t=await setup('exec','c1-litellm',baseSettings);assert(extensionApi);const cases=[];
async function probe(name,cmd,args,options,check){const start=Date.now();const result=await extensionApi.exec(cmd,args,options);const c={name,command:[cmd,...args],cwd:t.session.cwd,options,result,durationMs:Date.now()-start};save(name,c);check(result,c);cases.push(c);}
await probe('combined-cap',process.execPath,['-e',"process.stdout.write('abcdef');setTimeout(()=>process.stderr.write('12345678'),30);setTimeout(()=>{},300)"],{maxBuffer:10},x=>{assert.equal(Buffer.byteLength(x.stdout)+Buffer.byteLength(x.stderr),10);assert(x.truncated);assert.notEqual(x.code,0);});
await probe('split-utf8',process.execPath,['-e',"const b=Buffer.from('中😀文');for(let i=0;i<b.length;i++)setTimeout(()=>{process.stdout.write(b.subarray(i,i+1));process.stderr.write(b.subarray(i,i+1))},i*40)"],{},x=>{assert.equal(x.stdout,'中😀文');assert.equal(x.stderr,'中😀文');assert.equal(x.truncated,false);assert.equal(x.code,0);});
await probe('spawn-error','c1-r2-missing-executable-4a249bca',[],{},x=>{assert.notEqual(x.code,0);assert.match(x.stderr,/ENOENT|not found/i);});
await probe('timeout',process.execPath,['-e','setInterval(()=>{},1000)'],{timeout:100},(x,c)=>{assert(x.killed);assert(c.durationMs<7000);});
const control=new AbortController();setTimeout(()=>control.abort(),100);await probe('abort',process.execPath,['-e','setInterval(()=>{},1000)'],{signal:control.signal},(x,c)=>{assert(x.killed);assert(c.durationMs<7000);});
let invalid;try{await extensionApi.exec(process.execPath,[],{maxBuffer:-1})}catch(e){invalid=String(e)}assert.match(invalid,/RangeError/);save('invalid-maxBuffer',{invalid});
t.session.dispose();save('summary',{environment:{platform:process.platform,node:process.version},cases:cases.map(x=>({name:x.name,durationMs:x.durationMs,result:x.result})),invalid});console.log('actual pi.exec cases',cases.length,'plus invalid option; Windows does not prove POSIX ignored SIGTERM escalation');
