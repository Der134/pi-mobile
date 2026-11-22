import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
// DS3 copy of lead/C3-R4-latest-review/pipeline/safe_fixture_server.mjs: request
// metadata only, no body/response archived; adds serial timestamps and tool ids.
const [original,logDir,report]=process.argv.slice(2);
const append=fs.appendFileSync;
const target=path.resolve(logDir,'requests.jsonl');
const requests=[];
fs.appendFileSync=function(file,data,...rest){
 if(path.resolve(String(file))!==target)return append.call(fs,file,data,...rest);
 const row=JSON.parse(String(data));
 requests.push({at:Date.now(),serial:row.serial,mode:row.mode,followup:row.followup,
   responseBytes:Buffer.byteLength(row.response),requestBytes:Buffer.byteLength(JSON.stringify(row.body)),
   c1ToolDeclared:row.body.tools?.some(tool=>tool.function?.name==='c1_multi')??false,
   toolIds:row.body.messages.filter(message=>message.role==='tool').map(message=>message.tool_call_id),
   deliberateDisconnect:row.deliberateDisconnect});
};
const {createFixtureServer}=await import(pathToFileURL(original));
const server=createFixtureServer(logDir);
server.listen(0,'127.0.0.1',()=>console.log(JSON.stringify({ready:true,port:server.address().port})));
process.stdin.setEncoding('utf8');
process.stdin.on('data',chunk=>{if(chunk.trim()==='stop')server.close(()=>{fs.writeFileSync(report,JSON.stringify({scope:'original response generator; request log redirected to metadata only, no body or response archived',requests},null,2));process.exit(0);});});
