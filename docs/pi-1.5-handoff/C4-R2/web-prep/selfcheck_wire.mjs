// Actual fixed OpenAI SDK consumption of the fixture SSE; no web tools or App.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
const {default:OpenAI}=await import(pathToFileURL(process.argv[2]));
const client=new OpenAI({apiKey:'synthetic-local-only',baseURL:process.argv[3]+'/v1',maxRetries:0});
const messages=[{role:'user',content:'probe-C4 wire-only selfcheck; no actual web tool execution'}];
const observations=[];
for (const expected of ['fetch_content','web_search','source_check',null]) {
  const stream=await client.chat.completions.create({model:'probe-c4-r2-model',messages,stream:true});
  let tool, text='';
  for await (const chunk of stream) {
    const delta=chunk.choices[0]?.delta;
    if (delta?.tool_calls?.[0]) tool=delta.tool_calls[0];
    text+=delta?.content??'';
  }
  observations.push({tool,text});
  if (expected) {
    assert.equal(tool?.function?.name,expected);
    JSON.parse(tool.function.arguments);
    messages.push({role:'assistant',content:null,tool_calls:[{id:tool.id,type:'function',function:tool.function}]});
    messages.push({role:'tool',tool_call_id:tool.id,content:'Wire-only placeholder; the real extension has not executed this tool.'});
  } else assert(text.includes('probe-C4-web-complete'));
}
fs.writeFileSync(process.argv[4],JSON.stringify({scope:'host fixed OpenAI SDK SSE parsing only; no App or extension execution',observations},null,2));
console.log(JSON.stringify({sdk:'fixed engine OpenAI 7.19.0',streamedTurns:observations.length}));
