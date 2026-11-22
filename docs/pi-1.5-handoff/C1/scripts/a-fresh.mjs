import fs from 'node:fs';import path from 'node:path';import http from 'node:http';import {spawn,execFileSync} from 'node:child_process';import {once} from 'node:events';import {createGzip} from 'node:zlib';import assert from 'node:assert/strict';import crypto from 'node:crypto';
const root=process.env.C1_ROOT,out=path.join(root,'delivery','a-fresh');fs.mkdirSync(out,{recursive:true});
const save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let current;
const frame=(delta,finish=null,usage)=>'data: '+JSON.stringify({id:'c1-stream',object:'chat.completion.chunk',model:'c1-stream',choices:[{index:0,delta,finish_reason:finish}],...(usage?{usage}: {})})+'\n\n';
const server=http.createServer(async(req,res)=>{
 let raw='';for await(const d of req)raw+=d;const body=JSON.parse(raw);const c=current;assert(c);c.requests.push({url:req.url,body});
 res.writeHead(200,{'Content-Type':'text/event-stream'});
 if(body.messages.at(-1)?.role==='tool'){res.end(frame({role:'assistant',content:'C1 final'})+frame({},'stop',{prompt_tokens:100,completion_tokens:5,total_tokens:105})+'data: [DONE]\n\n');return;}
 const args=JSON.stringify({content:c.payload,wait:c.mode==='abort-tool'});let response=frame({role:'assistant',content:'C1 prefix 中文'});
 response+=frame({tool_calls:[{index:0,id:'call-c1',type:'function',function:{name:'c1_echo',arguments:''}}]});
 for(let i=0;i<args.length;i+=4096)response+=frame({tool_calls:[{index:0,function:{arguments:args.slice(i,i+4096)}}]});
 response+=frame({},'tool_calls',{prompt_tokens:100,completion_tokens:50,total_tokens:150})+'data: [DONE]\n\n';
 const bytes=Buffer.from(response);c.responseBytes=bytes.length;c.writeCalls=0;c.responseSha256=crypto.createHash('sha256').update(bytes).digest('hex');
 fs.writeFileSync(path.join(out,c.name+'.response.sse.gz'),await new Promise((resolve,reject)=>{const z=createGzip(),b=[];z.on('data',x=>b.push(x));z.on('end',()=>resolve(Buffer.concat(b)));z.on('error',reject);z.end(bytes);}));
 const limit=c.mode==='interrupt'?Math.floor(bytes.length/2):bytes.length;
 try{
  for(let i=0;i<limit;i+=c.chunk){if(res.destroyed)break;const end=Math.min(limit,i+c.chunk);c.writeCalls++;if(!res.write(bytes.subarray(i,end)))await new Promise(resolve=>{const done=()=>{res.off('drain',done);res.off('close',done);resolve();};res.once('drain',done);res.once('close',done);});if(c.mode==='abort-stream')await sleep(2);}
  if(c.mode==='interrupt')res.destroy();else res.end();
 }catch(e){c.transportError=String(e);}
});server.listen(0,'127.0.0.1');await once(server,'listening');const port=server.address().port;const results=[];
for(const version of ['130','150'])for(let trial=1;trial<=5;trial++)for(const spec of [90*1024,500*1024].flatMap(bytes=>[1,7,4096].map(chunk=>({bytes,chunk})))){
 const dir=path.join(root,'runtime','a-fresh-'+version+'-'+trial+'-'+spec.bytes+'-'+spec.chunk);for(const sub of ['agent','agent/extensions','home','cwd','tmp'])fs.mkdirSync(path.join(dir,sub),{recursive:true});
 fs.copyFileSync(path.join(root,'a-extension.ts'),path.join(dir,'agent/extensions/c1.ts'));
 fs.writeFileSync(path.join(dir,'agent/models.json'),JSON.stringify({providers:{'c1-stream':{baseUrl:`http://127.0.0.1:${port}/v1`,apiKey:'C1-FAKE-ONLY',api:'openai-completions',models:[{id:'c1-stream',name:'C1 local SSE',reasoning:false,input:['text'],cost:{input:0,output:0,cacheRead:0,cacheWrite:0},contextWindow:1000000,maxTokens:1000000}]}}}));
 fs.writeFileSync(path.join(dir,'agent/settings.json'),JSON.stringify({compaction:{enabled:false},retry:{enabled:false,maxRetries:0},providerRetry:{maxRetries:0},defaultProvider:'c1-stream',defaultModel:'c1-stream'}));
 const env={...process.env,PI_CODING_AGENT_DIR:path.join(dir,'agent'),HOME:path.join(dir,'home'),USERPROFILE:path.join(dir,'home'),TMPDIR:path.join(dir,'tmp'),TMP:path.join(dir,'tmp'),TEMP:path.join(dir,'tmp')};
 const cli=path.join(root,'engine'+version,'pi-apk/dist/cli.js');const child=spawn(process.execPath,[cli,'--mode','rpc','--no-session','--offline'],{cwd:path.join(dir,'cwd'),env,stdio:['pipe','pipe','pipe']});
 save(version+'-'+trial+'-'+spec.bytes+'-'+spec.chunk+'.launch',{exe:process.execPath,cli,args:['--mode','rpc','--no-session','--offline'],cwd:path.join(dir,'cwd'),pid:child.pid,env:{PI_CODING_AGENT_DIR:env.PI_CODING_AGENT_DIR,HOME:env.HOME,TMPDIR:env.TMPDIR}});
 const err=fs.createWriteStream(path.join(out,version+'-'+trial+'-'+spec.bytes+'-'+spec.chunk+'.stderr'));child.stderr.pipe(err);let buffer='',seq=0;const pending=new Map();let sink=null,events=[];
 const rpc=o=>new Promise((resolve,reject)=>{const id='c1-'+(++seq);const timer=setTimeout(()=>{pending.delete(id);reject(new Error('RPC timeout '+o.type));},180000);pending.set(id,{resolve,timer});child.stdin.write(JSON.stringify({...o,id})+'\n');});
 child.stdout.setEncoding('utf8');child.stdout.on('data',chunk=>{sink?.write(chunk);buffer+=chunk;let n;while((n=buffer.indexOf('\n'))>=0){const line=buffer.slice(0,n);buffer=buffer.slice(n+1);if(!line.trim())continue;const e=JSON.parse(line);if(e.type==='response'){const p=pending.get(e.id);if(p){clearTimeout(p.timer);pending.delete(e.id);p.resolve(e);}}if(current&&current.version===version){current.frameCounts[e.type]=(current.frameCounts[e.type]??0)+1;if(e.type!=='message_update')events.push(e);if(e.type==='message_update'&&JSON.stringify(e).includes('partialJson'))current.partialLeak=true;if(((e.type==='tool_execution_update'&&current.mode==='abort-tool')||(e.type==='message_update'&&e.assistantMessageEvent?.type==='toolcall_delta'&&current.mode==='abort-stream'))&&!current.abortSent){current.abortSent=true;rpc({type:'abort'}).then(x=>current.abortResponse=x);}}}});
 assert((await rpc({type:'get_state'})).success);assert((await rpc({type:'set_model',provider:'c1-stream',modelId:'c1-stream'})).success);
 const runs=[{...spec,repeat:trial,mode:'success'}];
 for(const run of runs){
  await rpc({type:'new_session'});events=[];
  const name=version+'-'+run.bytes+'-'+run.chunk+'-'+run.mode+'-'+run.repeat;
  current={...run,name,version,payload:'x'.repeat(run.bytes-6)+'中文',requests:[],frameCounts:{},partialLeak:false};
  const dest=fs.createWriteStream(path.join(out,name+'.rpc.jsonl.gz'));sink=createGzip();sink.pipe(dest);
  const start=Date.now();const response=await rpc({type:'prompt',message:'C1 SAME STREAM INPUT'});
  while(!events.some(e=>e.type==='agent_settled')&&Date.now()-start<300000)await sleep(20);
  const state=await rpc({type:'get_state'});const elapsedMs=Date.now()-start;
  const memory=execFileSync('powershell.exe',['-NoProfile','-Command',`(Get-Process -Id ${child.pid}).PeakWorkingSet64`],{encoding:'utf8',windowsHide:true}).trim();
  const gz=sink;sink=null;gz.end();await once(dest,'close');
  const toolMessage=events.find(e=>e.type==='message_end'&&e.message?.role==='assistant'&&e.message.content?.some(x=>x.type==='toolCall'));
  const args=toolMessage?.message.content.find(x=>x.type==='toolCall').arguments;
  const terminal=events.filter(e=>['tool_execution_end','message_end','agent_end','agent_settled'].includes(e.type)).map(e=>({type:e.type,role:e.message?.role,stopReason:e.message?.stopReason,aborted:e.aborted,isError:e.isError}));
  const result={...current,payload:undefined,requests:current.requests.map(r=>({url:r.url,bodySha256:crypto.createHash('sha256').update(JSON.stringify(r.body)).digest('hex')})),response,state,elapsedMs,peakWorkingSetBytes:Number(memory),memoryScope:run.mode==='success'?'fresh engine process peak for this case':'same trial process peak after preceding success',pending:pending.size,argsEqual:args?.content===current.payload,terminal,events};save(name,result);results.push({...result,events:undefined});
  console.log(JSON.stringify({name,elapsedMs,argsEqual:result.argsEqual,settled:result.frameCounts.agent_settled,pending:result.pending}));
  assert(events.some(e=>e.type==='agent_settled'));assert.equal(pending.size,0);assert(!current.partialLeak);if(run.mode==='success')assert(result.argsEqual);if(run.mode==='abort-stream'){assert(current.abortSent);assert.equal(current.frameCounts.tool_execution_start??0,0);}
  if(run.mode==='success')assert.equal(result.frameCounts.tool_execution_start,1);
 }
 current=null;child.stdin.end();const [code,signal]=await once(child,'exit');save(version+'-'+trial+'-'+spec.bytes+'-'+spec.chunk+'.exit',{code,signal});
}
server.close();save('summary',results);
