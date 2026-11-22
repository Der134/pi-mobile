import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const engine=path.resolve(process.argv[2]), output=path.resolve(process.argv[3]);
const load=relative=>import(pathToFileURL(path.join(engine,relative)));
const {validateToolArguments}=await load('node_modules/@earendil-works/pi-ai/dist/utils/validation.js');
const {Agent}=await load('node_modules/@earendil-works/pi-agent-core/dist/agent.js');
const {fauxProvider,fauxAssistantMessage,fauxToolCall}=await load('node_modules/@earendil-works/pi-ai/dist/providers/faux.js');
const D7='http://json-schema.org/draft-07/schema#',D19='https://json-schema.org/draft/2019-09/schema',D20='https://json-schema.org/draft/2020-12/schema';
const cases=[
 {name:'draft7 JSON rejects invalid text',schema:{$schema:D7,type:'object',properties:{payload:{contentMediaType:'application/json'}}},args:{payload:'{:}'},valid:false},
 {name:'draft7 JSON accepts actual JSON',schema:{$schema:D7,type:'object',properties:{payload:{contentMediaType:'application/json'}}},args:{payload:'{"n":1}'},valid:true},
 {name:'draft7 base64 rejects invalid alphabet',schema:{$schema:D7,type:'object',properties:{payload:{contentEncoding:'base64'}}},args:{payload:'%not-base64'},valid:false},
 {name:'draft7 base64 rejects encoded invalid JSON',schema:{$schema:D7,type:'object',properties:{payload:{contentEncoding:'base64',contentMediaType:'application/json'}}},args:{payload:'ezp9Cg=='},valid:false},
 {name:'draft7 base64 rejects JSON that is not base64',schema:{$schema:D7,type:'object',properties:{payload:{contentEncoding:'base64',contentMediaType:'application/json'}}},args:{payload:'{}'},valid:false},
 {name:'draft7 base64 JSON accepts UTF8',schema:{$schema:D7,type:'object',properties:{payload:{contentEncoding:'base64',contentMediaType:'application/json'}}},args:{payload:Buffer.from('{"text":"中文😀"}').toString('base64')},valid:true},
 {name:'historic resource ignores prefixItems',schema:{$schema:D20,type:'object',$defs:{old:{$id:'https://runtime.test/old',$schema:D19,type:'array',prefixItems:[{type:'string'}]}},properties:{payload:{$ref:'https://runtime.test/old'}}},args:{payload:[1,2,3]},valid:true},
 {name:'future resource enforces dependentRequired',schema:{$schema:D7,type:'object',definitions:{modern:{$id:'https://runtime.test/modern',$schema:D20,dependentRequired:{foo:['bar']}}},properties:{payload:{$ref:'https://runtime.test/modern'}}},args:{payload:{foo:1}},valid:false},
 {name:'future resource accepts dependency present',schema:{$schema:D7,type:'object',definitions:{modern:{$id:'https://runtime.test/modern',$schema:D20,dependentRequired:{foo:['bar']}}},properties:{payload:{$ref:'https://runtime.test/modern'}}},args:{payload:{foo:1,bar:2}},valid:true},
 {name:'2020 content remains annotation',schema:{$schema:D20,type:'object',properties:{payload:{contentEncoding:'base64',contentMediaType:'application/json'}}},args:{payload:'{}'},valid:true},
 {name:'existing numeric coercion remains',schema:{type:'object',properties:{count:{type:'integer'}}},args:{count:'42'},expected:{count:42},valid:true},
];
const results=[];
let fetchCalls=0;
globalThis.fetch=async()=>{fetchCalls++;throw Error('unexpected external request');};
for(const item of cases){
 const before=structuredClone(item.args),tool={name:'schema_probe',label:'schema probe',description:'isolated schema validation',parameters:item.schema};
 let value,error;
 try{value=validateToolArguments(tool,{name:tool.name,id:'validation',arguments:item.args});}catch(e){error=e.message;}
 assert.equal(error===undefined,item.valid,item.name);
 assert.deepEqual(item.args,before,'validation must preserve tool call arguments');
 if(item.valid)assert.deepEqual(value,item.expected??before,item.name);
 let executions=0;
 const faux=fauxProvider({tokenSize:{min:32,max:32}});
 faux.setResponses([fauxAssistantMessage([fauxToolCall(tool.name,item.args,{id:'call:1'})],{stopReason:'toolUse'}),fauxAssistantMessage('SCHEMA-RUNTIME-DONE')]);
 const agent=new Agent({initialState:{systemPrompt:'Run the supplied isolated tool.',model:faux.getModel(),tools:[{...tool,execute:async(_id,args)=>{executions++;return{content:[{type:'text',text:JSON.stringify(args)}],details:args};}}]},streamFn:(_model,context,options)=>faux.provider.streamSimple(faux.getModel(),context,options)});
 const events=[];agent.subscribe(e=>events.push(e));
 await agent.prompt('probe');
 const ends=events.filter(e=>e.type==='tool_execution_end');
 assert.equal(ends.length,1,item.name);
 assert.equal(ends[0].isError,!item.valid,item.name);
 assert.equal(executions,item.valid?1:0,item.name);
 assert.equal(faux.state.callCount,2,item.name);
 const final=agent.state.messages.at(-1);
 assert.equal(final.role,'assistant');assert.equal(final.content[0].text,'SCHEMA-RUNTIME-DONE');
 results.push({name:item.name,expectedValid:item.valid,actualValid:error===undefined,value,error,executions,fauxRequests:faux.state.callCount,toolEnd:ends[0],finalText:final.content[0].text});
}
assert.equal(fetchCalls,0);
const report={node:process.version,engine,scope:'real packaged pi-ai validator and Agent loop with local faux provider; no Android or real provider claim',cases:results,fetchCalls,paidRequests:0};
fs.writeFileSync(output,JSON.stringify(report,null,2));
console.log(JSON.stringify({cases:results.length,agentLoops:results.length,fauxRequests:results.length*2,fetchCalls}));
