import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';
const root=process.env.C1_ROOT,out=path.join(root,'delivery','q-tools-v3');fs.mkdirSync(out,{recursive:true});
const load=p=>import(pathToFileURL(path.join(root,'engine150/pi-apk',p)));const save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2));
const {ModelRuntime}=await load('dist/core/model-runtime.js');const {AuthStorage}=await load('dist/core/auth-storage.js');const {normalizeContext}=await load('node_modules/@earendil-works/pi-ai/dist/utils/transcript.js');
const runtime=await ModelRuntime.create({credentials:AuthStorage.inMemory(Object.fromEntries(['openai','opencode','google','github-copilot'].map(p=>[p,{type:'api_key',key:'C1-FAKE'}]))),modelsPath:null});
let active;globalThis.fetch=async(input,init={})=>{
 const request=input instanceof Request?input:null;const url=request?.url??String(input);const raw=init.body??(request?await request.text():'{}');const body=JSON.parse(raw);let response;
 if(active.model.api==='openai-responses'){response='data: '+JSON.stringify({type:'response.completed',response:{id:'c1',object:'response',status:'completed',model:active.model.id,output:[],usage:{input_tokens:100,output_tokens:5,total_tokens:105}}})+'\n\n';}
 else if(active.model.api==='google-generative-ai')response='data: '+JSON.stringify({candidates:[{index:0,content:{role:'model',parts:[{text:'C1 done'}]},finishReason:'STOP'}],usageMetadata:{promptTokenCount:100,candidatesTokenCount:5,totalTokenCount:105}})+'\n\n';
 else if(active.model.api==='openai-decisions')response=JSON.stringify({answers:[{name:'approved',type:'predicate',probability:0.9}],usage:{input_tokens:100,output_tokens:5}});
 else response='data: '+JSON.stringify({id:'c1',model:active.model.id,choices:[{index:0,delta:{role:'assistant',content:'C1 done'},finish_reason:'stop'}],usage:{prompt_tokens:100,completion_tokens:5,total_tokens:105}})+'\n\ndata: [DONE]\n\n';
 active.requests.push({url,body,response});return new Response(response,{headers:{'content-type':active.model.api==='openai-decisions'?'application/json':'text/event-stream'}});
};
const usage={input:0,output:0,cacheRead:0,cacheWrite:0,totalTokens:0,cost:{input:0,output:0,cacheRead:0,cacheWrite:0,total:0}};
const tool={name:'bash',description:'C1 tool',parameters:{type:'object',properties:{command:{type:'string'}},required:['command']}};
function history(text){return [{role:'user',content:'W0-REQUEST: Run the command',timestamp:1},{role:'assistant',content:[{type:'toolCall',id:'tool-1',name:'bash',arguments:{command:'true'}}],api:'openai-completions',provider:'github-copilot',model:'gemini-3.8-flash',usage,stopReason:'toolUse',timestamp:2},{role:'toolResult',toolCallId:'tool-1',toolName:'bash',content:[{type:'text',text}],isError:false,timestamp:3}];}
const results=[];
for(const [provider,id]of [['openai','gpt-5.4'],['openai','gpt-5.5'],['opencode','gpt-5.4'],['opencode','gpt-5.5'],['github-copilot','gemini-3.8-flash'],['google','gemini-2.5-flash']]){
 const model=runtime.getModel(provider,id);assert(model,provider+'/'+id+' absent');
 for(const [index,text]of ['', '\r\n',' \n\t'].entries()){
  const name=provider+'-'+id+'-blank-'+index;active={model,requests:[]};const context={tools:[tool],messages:history(text)};const result=await runtime.complete(model,context,{apiKey:'C1-FAKE',maxRetries:0});save(name,{model,context,result,requests:active.requests});assert.equal(active.requests.length,1);assert.equal(result.stopReason,'stop');
  const body=active.requests[0].body;
  if(model.api==='openai-responses')assert.equal(body.input.find(x=>x.type==='function_call_output').output,'(no tool output)');
  else if(model.api==='openai-completions')assert.equal(body.messages.find(x=>x.role==='tool').content,'(no tool output)');
  else if(model.api==='google-generative-ai')assert.equal(body.contents.flatMap(x=>x.parts).find(x=>x.functionResponse).functionResponse.response.output,'');
  if(['gpt-5.4','gpt-5.5'].includes(id))assert(body.tools.some(t=>t.name==='bash'||t.function?.name==='bash'));
  results.push({name,requests:active.requests.length,stop:result.stopReason});
 }
}
// Const translation uses the real Google request builder. Literal data is retained in history.
const google=runtime.getModel('google','gemini-2.5-flash');const schema=JSON.parse('{"type":"object","properties":{"mode":{"const":"fixed"},"literal":{"type":"object","default":{"const":"literal-data"},"examples":[{"const":"example"}],"enum":[{"const":"enum-data"}]},"__proto__":{"const":"proto-value"}},"required":["mode"]}');
active={model:google,requests:[]};const result=await runtime.complete(google,{tools:[{name:'const_probe',description:'C1 const',parameters:schema}],messages:[{role:'user',content:'Literal: {"const":"literal-data"}',timestamp:1}]},{apiKey:'C1-FAKE',maxRetries:0});save('google-const',{model:google,schema,result,requests:active.requests});assert.equal(active.requests.length,1);assert.equal(result.stopReason,'stop');
const declaration=active.requests[0].body.tools[0].functionDeclarations[0];assert.deepEqual((declaration.parameters??declaration.parametersJsonSchema).properties.mode.enum,['fixed']);const converted=(declaration.parameters??declaration.parametersJsonSchema).properties;assert.deepEqual(converted.literal,schema.properties.literal);assert.deepEqual(converted['__proto__'].enum,['proto-value']);
// Two subsequent requests retain their common transcript prefix after a tool removal.
for(const [provider,id]of [['openai','gpt-5.4'],['github-copilot','gemini-3.8-flash'],['google','gemini-2.5-flash']]){
 const model=runtime.getModel(provider,id),name=provider+'-tool-removal';active={model,requests:[]};const transcript=normalizeContext({tools:[tool],messages:history('ok')});
 await runtime.complete(model,transcript,{apiKey:'C1-FAKE',maxRetries:0});
 const without=normalizeContext({tools:[],messages:[...history('ok'),{role:'user',content:'Continue without tools',timestamp:4}]});
 await runtime.complete(model,without,{apiKey:'C1-FAKE',maxRetries:0});await runtime.complete(model,without,{apiKey:'C1-FAKE',maxRetries:0});save(name,{model,requests:active.requests});assert.deepEqual(active.requests[1].body,active.requests[2].body);
}
const classifier=runtime.models.getModelsOfType('classifier','openai')[0];assert(classifier);active={model:classifier,requests:[]};const context={state:{text:'yes'},images:[{mimeType:'image/png',data:fs.readFileSync(path.join(root,'delivery/images/alpha.png')).toString('base64')}],questions:{approved:{type:'bool',instructions:'Does this express approval?',criteria:{true:'Approval',false:'No approval'}}}};
const classification=await runtime.models.classify(classifier,context,{apiKey:'C1-FAKE',maxRetries:0});save('classifier-images',{classifier,context,result:classification,requests:active.requests});assert.equal(active.requests.length,1);assert.equal(classification.stopReason,'stop');assert.equal(active.requests[0].body.input[0].content[1].type,'input_image');
save('summary',results);console.log('Q tools complete',results.length);
