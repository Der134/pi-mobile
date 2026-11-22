from run import *
s=(ROOT/'q.mjs').read_text(encoding='utf-8').split('const baseSettings=')[0]
s=s.replace("'delivery','q-v3'","'delivery','q-more'").replace("'q-v3-'+name","'q-more-'+name")
s=s.replace("runtime.getModel(provider,'gemini-3.8-flash')","runtime.getModel(provider,provider==='zai'?'glm-4.7':'gemini-3.8-flash')")
s+='''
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
'''
(ROOT/'q-more.mjs').write_text(s,encoding='utf-8')
