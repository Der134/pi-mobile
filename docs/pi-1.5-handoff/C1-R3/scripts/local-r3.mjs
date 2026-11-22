import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {syncBuiltinESMExports} from 'node:module';
import assert from 'node:assert/strict';
const root=process.env.C1_ROOT,out=path.join(root,'delivery/local-r3');assert(!fs.existsSync(out));fs.mkdirSync(out);
const load=p=>import(pathToFileURL(path.join(root,'engine150/pi-apk',p)));
const save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2));
const {StreamingJsonParser,ToolCallArgumentsStream}=await load('node_modules/@earendil-works/pi-ai/dist/utils/streaming-json.js');
const samples=['{"text":"中文\\n😀","items":[1,true,null,{"x":"a\\\"b"}]}','{"__proto__":{"safe":1},"n":-2.3e4,"list":[]}'];
const parserResults=[];
for(const input of samples)for(const width of [1,2,7,64]){
 const parser=new StreamingJsonParser(),tools=new ToolCallArgumentsStream(),held=[],changes=[];
 for(let i=0;i<input.length;i+=width){const piece=input.slice(i,i+width);changes.push({piece,changes:parser.append(piece)});const snapshot=parser.snapshot(),args=tools.append(piece);held.push([snapshot,JSON.stringify(snapshot),args,JSON.stringify(args)]);}
 for(const [a,b,c,d]of held){assert.equal(JSON.stringify(a),b);assert.equal(JSON.stringify(c),d);}
 assert.deepEqual(parser.snapshot(),JSON.parse(input));assert.deepEqual(tools.finish().arguments,JSON.parse(input));assert(changes.some(x=>x.changes.length));parserResults.push({input,width,changes,snapshots:held.map(x=>x[0]),final:tools.finish()});
}save('parser',parserResults);
const {createFauxCore,fauxAssistantMessage,fauxToolCall}=await load('node_modules/@earendil-works/pi-ai/dist/index.js');
const {normalizeContext}=await load('node_modules/@earendil-works/pi-ai/dist/utils/transcript.js');
const faux=createFauxCore({tokenSize:{min:1,max:1},tokensPerSecond:0});const args={text:'abcdefghijklmnop中文',count:12};faux.setResponses([fauxAssistantMessage([fauxToolCall('echo',args)],{stopReason:'toolUse'})]);
const events=[];for await(const e of faux.stream(faux.getModel(),normalizeContext({messages:[{role:'user',content:'probe',timestamp:1}]}),{}))events.push(structuredClone(e));
const deltas=events.filter(e=>e.type==='toolcall_delta');assert(deltas.length>1);assert.equal(faux.state.callCount,1);assert(deltas.some(e=>e.partial.content.some(c=>c.type==='toolCall'&&c.arguments.text?.length>0&&c.arguments.text.length<args.text.length)));assert.deepEqual(events.at(-1).message.content[0].arguments,args);save('faux',{args,events,state:faux.state});
const {SessionManager}=await load('dist/core/session-manager.js');const dir=path.join(root,'runtime/local-r3');fs.mkdirSync(dir,{recursive:true});
const sm=SessionManager.create(dir,dir),first=sm.appendMessage({role:'user',content:'first',timestamp:1}),file=sm.getSessionFile();const before=fs.readFileSync(file),beforeEntries=sm.getEntries(),append=fs.appendFileSync;let writes=0,error;
fs.appendFileSync=(p,...a)=>{if(path.resolve(p)===path.resolve(file)){writes++;const e=new Error('C1-R3 controlled disk write failure');e.code='EIO';throw e;}return append(p,...a);};syncBuiltinESMExports();
try{sm.appendMessage({role:'user',content:'must-not-persist',timestamp:2});}catch(e){error={message:e.message,code:e.code,stack:e.stack};}finally{fs.appendFileSync=append;syncBuiltinESMExports();}
assert.equal(writes,1);assert.equal(error.code,'EIO');assert.equal(sm.getLeafId(),first);assert.deepEqual(sm.getEntries(),beforeEntries);assert.deepEqual(fs.readFileSync(file),before);
const second=sm.appendMessage({role:'user',content:'after-recovery',timestamp:3});assert.equal(sm.getEntry(second).parentId,first);const reopened=SessionManager.open(file,dir);assert.deepEqual(reopened.getBranch().map(e=>e.id),[first,second]);save('session-write',{file,first,second,writes,error,beforeEntries,after:sm.getEntries(),reopened:reopened.getBranch()});fs.copyFileSync(file,path.join(out,'session.jsonl'));
for(let i=0;i<2000;i++)sm.appendCustomEntry('fork-probe',{index:i});const open=fs.openSync,close=fs.closeSync,observed=[];fs.openSync=(...args)=>{const fd=open(...args);observed.push({operation:'open',path:String(args[0]),fd});return fd;};fs.closeSync=fd=>{observed.push({operation:'close',fd});return close(fd);};syncBuiltinESMExports();let fork;
try{fork=sm.createBranchedSession(sm.getLeafId());}finally{fs.openSync=open;fs.closeSync=close;syncBuiltinESMExports();}
assert.equal(observed.filter(x=>x.operation==='open').length,1);assert.equal(observed.filter(x=>x.operation==='close').length,1);const forked=SessionManager.open(fork,dir);assert.equal(forked.getBranch().length,2002);save('fork',{observed,entries:forked.getEntries().length,branch:forked.getBranch().map(e=>({id:e.id,parentId:e.parentId}))});fs.copyFileSync(fork,path.join(out,'fork.jsonl'));
save('summary',{parserCases:parserResults.length,fauxCalls:faux.state.callCount,fauxDeltas:deltas.length,failedWrites:writes,recoveryWrites:1,forkEntries:2002,opens:observed.filter(x=>x.operation==='open').length});
