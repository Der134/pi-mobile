import fs from 'node:fs';
import {fauxProvider,fauxAssistantMessage,fauxToolCall} from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-direct-closeout-20261106-kjhiqig5/engine/pi-apk/node_modules/%40earendil-works/pi-ai/dist/providers/faux.js";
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
export default function(pi){
 const faux=fauxProvider({tokenSize:{min:128,max:128}});
 const model=faux.getModel();
 faux.setResponses([fauxAssistantMessage(cases.map((c,i)=>fauxToolCall('probe_schema_'+i,c.args,{id:'schema:'+i})),{stopReason:'toolUse'}),fauxAssistantMessage('BUNDLED-SCHEMA-DONE')]);
 pi.registerProvider('faux',{api:model.api,baseUrl:model.baseUrl,apiKey:'probe-local-only',models:[model],streamSimple:(_model,context,options)=>faux.provider.streamSimple(model,context,options)});
 for(const [i,c] of cases.entries())pi.registerTool({name:'probe_schema_'+i,label:c.name,description:c.name,parameters:c.schema,execute:async(_id,args)=>{fs.appendFileSync(process.env.PROBE_EXECUTIONS,JSON.stringify({i,args})+'\n');return {content:[{type:'text',text:JSON.stringify(args)}],details:args};}});
 pi.on('agent_end',()=>{fs.writeFileSync(process.env.PROBE_FAUX_STATE,JSON.stringify({calls:faux.state.callCount,cases:cases.map((c,i)=>({i,name:c.name,valid:c.valid,expected:c.expected??c.args}))}));});
}
