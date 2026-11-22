// DS4 fork of C4-R1 replay-web.mjs (own TEMP paths via W4_ROOT; adds web-activity frame capture)
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import { beginSession } from './w4-rpc.mjs';

const base = process.env.W4_ROOT;
assert(base);
const iana = process.argv.includes('--iana');
const publicUrl = 'https://www.iana.org/domains/reserved';
const root = path.join(base, iana ? 'webcase-public-iana' : 'webcase');
for (const dir of ['agent','cwd','home','logs']) fs.mkdirSync(path.join(root,dir),{recursive:true});
process.env.W4_ROOT = root;
const localRequests = [];
const server = http.createServer((req,res) => {
  const url = new URL(req.url,'http://127.0.0.1');
  localRequests.push({method:req.method,path:url.pathname,query:url.search});
  if (url.pathname === '/search') {
    res.writeHead(200,{'content-type':'application/json'});
    res.end(JSON.stringify({query:url.searchParams.get('q'),results:[{url:'http://127.0.0.1:'+server.address().port+'/article',title:'C4 controlled source',content:'The C4 controlled source states the fixture marker is DS4-LOCAL-731.',engine:'fixture',score:1}]}));
  } else {
    res.writeHead(200,{'content-type':'text/html; charset=utf-8'});
    res.end('<html><head><title>C4 controlled source</title></head><body><article><h1>DS4 local evidence</h1><p>The fixture marker is DS4-LOCAL-731. This sentence belongs to a controlled local sample, not a public search result.</p><p>Search and source checks use this paragraph through the fixed web-access package.</p></article></body></html>');
  }
});
await new Promise(r=>server.listen(0,'127.0.0.1',r));
const localUrl = 'http://127.0.0.1:'+server.address().port+'/article';
const settings = {extensions:[path.join(base,'runtime/npm/pipocket-extensions/node_modules/pi-web-access/dist/index.js')],packages:[],sentinel:'probe-DS4-web'};
fs.writeFileSync(path.join(root,'agent/settings.json'),JSON.stringify(settings));
fs.writeFileSync(path.join(root,'agent/web-search.json'),JSON.stringify({searxngBaseUrl:'http://127.0.0.1:'+server.address().port,workflow:'none',ssrf:{allowRanges:['127.0.0.0/8']},fetchRouting:{providers:['http'],allowRemoteHostedProviders:false}}));
const script = [
  {toolCall:{name:'fetch_content',arguments:{url:localUrl}}},
  {toolCall:{name:'web_search',arguments:{query:'DS4 controlled fixture',provider:'searxng'}}},
  {toolCall:{name:'source_check',arguments:{claim:'The fixture marker is DS4-LOCAL-731.',provider:'searxng',fetchContent:true}}},
  {toolCall:{name:'fetch_content',arguments:{url:publicUrl}}},
  {toolCall:{name:'web_search',arguments:{query:'DS4 no credentials',provider:'openai'}}},
  {text:'DS4 controlled and public web probe ended.'}
];
const session = beginSession({args:['-e',fileURLToPath(new URL('./w1-faux.ts',import.meta.url))],env:{W1_FAUX_SCRIPT:JSON.stringify(script)}});
let result;
try {
  await session.request({type:'get_commands'},60000);
  assert((await session.request({type:'set_model',provider:'w1faux',modelId:'w1-model'},10000)).success);
  assert((await session.request({type:'prompt',message:'Run the fixed controlled web samples.'},10000)).success);
  assert(await session.waitFor(f=>f.type==='agent_settled',180000),'agent_settled');
  const messages = await session.request({type:'get_messages'},10000);
  const curator = await session.request({type:'prompt',message:'/curator off'},10000);
  const websearch = await session.request({type:'prompt',message:'/websearch'},15000);
  await session.sleep(500);
  const out = session.transcript.filter(e=>e.dir==='out').map(e=>e.obj);
  const widgetFrames = out.filter(f=>f.method==='setWidget' && f.widgetKey);
  const webActivity = widgetFrames.filter(f=>f.widgetKey==='web-activity');
  const notifications = out.filter(f=>f.method==='notify').map(f=>f.message);
  result = {localUrl,publicUrl,localRequests,curatorOk:curator.success,websearchOk:websearch.success,
    notifications, widgetKeys:[...new Set(widgetFrames.map(f=>f.widgetKey))],
    webActivityFrames:webActivity.map(f=>({hasLines:!!f.widgetLines,lines:f.widgetLines||null,placement:f.widgetPlacement??f.placement??null})),
    configAfter:JSON.parse(fs.readFileSync(path.join(root,'agent/web-search.json'),'utf8'))};
  fs.writeFileSync(path.join(root,'logs/result.json'),JSON.stringify({...result,messages},null,2));
} finally {
  await session.finish(path.join(root,'logs/raw.json'),{killAfterMs:3000});
  server.close();
}
