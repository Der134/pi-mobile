from run import *
s=(ROOT/'c.mjs').read_text(encoding='utf-8').replace("'c-v3'","'c-http'")
s=s.replace("import fs from 'node:fs';","import http from 'node:http';import {once} from 'node:events';import fs from 'node:fs';")
pos=s.index('const configPath=')
s=s[:pos]+"""const httpRequests=[];const nativeFetch=globalThis.fetch;const httpServer=http.createServer(async(req,res)=>{if(req.method!=='POST'){res.writeHead(405).end();return;}let raw='';for await(const chunk of req)raw+=chunk;const m=JSON.parse(raw);httpRequests.push({method:req.method,headers:req.headers,body:m});fs.appendFileSync(path.join(out,'http-server.jsonl'),JSON.stringify(httpRequests.at(-1))+'\\n');if(m.id===undefined){res.writeHead(202).end();return;}let result;if(m.method==='initialize')result={protocolVersion:m.params.protocolVersion,serverInfo:{name:'C1 local HTTP',version:'1'},capabilities:{tools:{}}};else if(m.method==='tools/list')result={tools:[{name:'echo',description:'C1 HTTP echo',inputSchema:{type:'object',properties:{text:{type:'string'},delay:{type:'integer'}},required:['text']}}]};else if(m.method==='tools/call')result={content:[{type:'text',text:JSON.stringify(m.params.arguments)}]};else result={};res.writeHead(200,{'content-type':'application/json'}).end(JSON.stringify({jsonrpc:'2.0',id:m.id,result}));});httpServer.listen(0,'127.0.0.1');await once(httpServer,'listening');const httpUrl='http://127.0.0.1:'+httpServer.address().port+'/mcp';config.mcpServers={http:{url:httpUrl,headers:{'X-C1-Fake':'marker'},exposure:'direct',c1Unknown:'preserve'}};
"""+s[pos:]
s=s.replace("JSON.stringify(config));const configBefore", "'\\ufeff'+JSON.stringify(config));const configBefore")
s=s.replace("globalThis.fetch=async(url,init)=>{", "globalThis.fetch=async(url,init)=>{if(String(url instanceof Request?url.url:url).startsWith(httpUrl))return nativeFetch(url,init);")
a=s.index("await probe('direct'");b=s.index("save('config-preserved'",a)
s=s[:a]+"""await probe('http-coerce',[{name:'mcp__http__echo',args:{text:123,delay:'2.8'}}]);
await probe('hidden-reject',[{name:'mcp__http__echo',args:{delay:1}}]);
const actual=httpRequests.filter(r=>r.body.method==='tools/call');assert.equal(actual.length,1);assert.deepEqual(actual[0].body.params.arguments,{text:'123',delay:2});save('http-calls',{actual});
"""+s[b:]
s=s.replace("session.dispose();save('summary'","session.dispose();httpServer.closeAllConnections();httpServer.close();save('summary'")
(ROOT/'c-http.mjs').write_text(s,encoding='utf-8')
