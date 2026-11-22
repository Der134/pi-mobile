import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';
const root=process.env.C1_ROOT,out=path.join(root,'delivery/proxy-r2-v2');assert(!fs.existsSync(out));fs.mkdirSync(out,{recursive:true});
const ai=await import(pathToFileURL(path.join(root,'engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/index.js')));
const {streamProxy}=await import(pathToFileURL(path.join(root,'engine150/pi-apk/node_modules/@earendil-works/pi-agent-core/dist/proxy.js')));
const {stream:piStream}=await import(pathToFileURL(path.join(root,'engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/api/pi-messages.js')));
const model={id:'fixture',name:'C1-R2 proxy protocol fixture',api:'pi-messages',provider:'c1-local',baseUrl:'http://127.0.0.1:1',reasoning:false,input:['text'],cost:{input:0,output:0,cacheRead:0,cacheWrite:0},contextWindow:128000,maxTokens:4096};
const context=ai.normalizeContext({messages:[]}),usage={input:1,output:1,cacheRead:0,cacheWrite:0,totalTokens:2,cost:{input:0,output:0,cacheRead:0,cacheWrite:0,total:0}};
const save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2));
const text=JSON.stringify({path:'actual.txt',content:'x'.repeat(500*1024)}),wire=[{type:'start'},{type:'toolcall_start',contentIndex:0,id:'call-r2',toolName:'write'}];
for(let i=0;i<text.length;i+=32)wire.push({type:'toolcall_delta',contentIndex:0,delta:text.slice(i,i+32)});
wire.push({type:'toolcall_end',contentIndex:0,toolCall:{type:'toolCall',id:'call-r2',name:'write',arguments:JSON.parse(text),namespace:'dynamic_tools'}},{type:'done',reason:'toolUse',usage});
let current,requests=[];globalThis.fetch=async(url,init)=>{requests.push({url,body:JSON.parse(init.body),headers:{...init.headers,Authorization:'FAKE-ONLY'}});const bytes=new TextEncoder().encode(current);let at=0;const body=new ReadableStream({pull(c){if(at>=bytes.length){c.close();return;}const end=Math.min(at+4096,bytes.length);c.enqueue(bytes.slice(at,end));at=end;}});return new Response(body,{headers:{'content-type':'text/event-stream'}})};
const results=[];
for(const mode of ['proxy','pi-messages']){
 current=wire.map(e=>'data: '+JSON.stringify(e)+'\n\n').join('');fs.writeFileSync(path.join(out,mode+'.response.sse'),current);requests=[];
 const start=performance.now(),s=mode==='proxy'?streamProxy(model,context,{authToken:'C1-FAKE',proxyUrl:'http://127.0.0.1:1'}):piStream(model,context,{apiKey:'C1-FAKE',fetch:globalThis.fetch});
 let deltas=0,last=0;const samples=[];for await(const e of s){if(e.type==='toolcall_delta'){const b=e.partial.content[0];assert(Object.keys(b).every(k=>['arguments','id','name','type','namespace'].includes(k)));const n=b.arguments.content?.length??0;assert(n>=last);last=n;if(deltas++%500===0)samples.push({delta:deltas,length:n});}}
 const result=await s.result();assert.equal(result.stopReason,'toolUse');assert.equal(result.content[0].arguments.content.length,512000);assert.equal(result.content[0].namespace,'dynamic_tools');assert.equal(requests.length,1);
 const record={mode,inputBytes:Buffer.byteLength(text),payloadContentBytes:512000,deltas,durationMs:performance.now()-start,requests,samples,result};save(mode,record);results.push({mode,inputBytes:record.inputBytes,deltas,durationMs:record.durationMs});
}
for(const index of ['__proto__',4294967294,-1,0.5,'0',null])for(const type of ['text_start','text_delta']){
 const events=[{type:'start'},{type,contentIndex:index,delta:'x'},{type:'done',reason:'stop',usage}];current=events.map(e=>'data: '+JSON.stringify(e)+'\n\n').join('');requests=[];
 const s=piStream(model,context,{apiKey:'C1-FAKE',fetch:globalThis.fetch}),seen=[];for await(const e of s)seen.push(e);const result=await s.result();assert.equal(result.stopReason,'error');assert.match(result.errorMessage,/Invalid contentIndex/);assert.equal(requests.length,1);save('invalid-'+type+'-'+String(index),{events,requests,seen,result});results.push({type,index,stop:result.stopReason});
}
save('summary',results);console.log(JSON.stringify(results));
