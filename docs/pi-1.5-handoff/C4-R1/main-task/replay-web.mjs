import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import { beginSession } from './w4-rpc.mjs';

const base = process.env.W4_ROOT;
assert(base);
const allowFakeIp = process.argv.includes('--allow-fake-ip');
const iana = process.argv.includes('--iana');
const publicUrl = iana ? 'https://www.iana.org/domains/reserved' : 'https://example.com';
const root = path.join(base,iana ? 'webcase-public-iana' : allowFakeIp ? 'webcase-public-fakeip' : 'webcase');
for (const dir of ['agent','cwd','home','logs']) fs.mkdirSync(path.join(root,dir),{recursive:true});
process.env.W4_ROOT = root;
const localRequests = [];
const server = http.createServer((req,res) => {
  const url = new URL(req.url,'http://127.0.0.1');
  localRequests.push({method:req.method,path:url.pathname,query:url.search});
  if (url.pathname === '/search') {
    res.writeHead(200,{'content-type':'application/json'});
    res.end(JSON.stringify({query:url.searchParams.get('q'),results:[{url:`http://127.0.0.1:${server.address().port}/article`,title:'C4 controlled source',content:'The C4 controlled source states the fixture marker is C4-LOCAL-731.',engine:'fixture',score:1}]}));
  } else {
    res.writeHead(200,{'content-type':'text/html; charset=utf-8'});
    res.end('<html><head><title>C4 controlled source</title></head><body><article><h1>C4 local evidence</h1><p>The fixture marker is C4-LOCAL-731. This sentence belongs to a controlled local sample, not a public search result.</p><p>Search and source checks use this paragraph through the fixed web-access package.</p></article></body></html>');
  }
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const localUrl = `http://127.0.0.1:${server.address().port}/article`;
const settings = {extensions:[path.join(base,'runtime/npm/node_modules/pi-web-access/dist/index.js')],packages:[],sentinel:'probe-C4-web'};
fs.writeFileSync(path.join(root,'agent/settings.json'),JSON.stringify(settings));
fs.writeFileSync(path.join(root,'agent/web-search.json'),JSON.stringify({searxngBaseUrl:`http://127.0.0.1:${server.address().port}`,workflow:'none',ssrf:{allowRanges:allowFakeIp ? ['127.0.0.0/8','198.18.0.0/15'] : ['127.0.0.0/8']},fetchRouting:{providers:['http'],allowRemoteHostedProviders:false}}));
const script = [
  {toolCall:{name:'fetch_content',arguments:{url:localUrl}}},
  {toolCall:{name:'web_search',arguments:{query:'C4 controlled fixture',provider:'searxng'}}},
  {toolCall:{name:'source_check',arguments:{claim:'The fixture marker is C4-LOCAL-731.',provider:'searxng',fetchContent:true}}},
  {toolCall:{name:'fetch_content',arguments:{url:publicUrl}}},
  {toolCall:{name:'web_search',arguments:{query:'C4 no credentials',provider:'openai'}}},
  {text:'C4 controlled and public web probe ended.'}
];
const session = beginSession({args:['-e',fileURLToPath(new URL('./w1-faux.ts',import.meta.url))],env:{W1_FAUX_SCRIPT:JSON.stringify(script)}});
let result;
try {
  const registry = await session.request({type:'get_commands'},60000);
  const model = await session.request({type:'set_model',provider:'w1faux',modelId:'w1-model'},10000);
  assert(model.success,JSON.stringify(model));
  const prompt = await session.request({type:'prompt',message:'Run the fixed controlled web samples.'},10000);
  const settled = await session.waitFor(f=>f.type==='agent_settled',120000);
  const messages = await session.request({type:'get_messages'},10000);
  const curator = await session.request({type:'prompt',message:'/curator off'},10000);
  const websearch = await session.request({type:'prompt',message:'/websearch'},15000);
  result = {localUrl,publicUrl,allowFakeIp,localRequests,registry,model,prompt,settled,messages,curator,websearch,configAfter:JSON.parse(fs.readFileSync(path.join(root,'agent/web-search.json'),'utf8'))};
  fs.writeFileSync(path.join(root,'logs/result.json'),JSON.stringify(result,null,2));
} finally {
  await session.finish(path.join(root,'logs/raw.json'),{killAfterMs:2000});
  server.close();
}
const tools = result.messages.data.messages.filter(m=>m.role==='toolResult');
console.log(JSON.stringify(tools.map(m=>({toolName:m.toolName,isError:m.isError,text:m.content?.filter(c=>c.type==='text').map(c=>c.text).join('\n').slice(0,180),details:m.details})),null,2));
assert(result.settled);
assert.equal(tools.length,5);
assert(tools[0].content.some(c=>c.text?.includes('C4-LOCAL-731')));
assert.equal(tools[1].isError,false);
assert.equal(tools[2].details.sourceCount,1);
assert(tools[2].details.passageCount>0);
assert.equal(result.configAfter.workflow,'none');
