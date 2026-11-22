import readline from 'node:readline';import fs from 'node:fs';
for await(const line of readline.createInterface({input:process.stdin})){
 const m=JSON.parse(line);fs.appendFileSync(process.env.C1_MARKER,JSON.stringify({time:Date.now(),...m})+'\n');if(m.id===undefined)continue;
 let result;if(m.method==='initialize')result={protocolVersion:m.params.protocolVersion,serverInfo:{name:'C1-R3 local',version:'1'},capabilities:{tools:{}}};
 else if(m.method==='tools/list')result={tools:[{name:'echo',description:'C1 R3 plain MCP schema',inputSchema:{type:'object',properties:{path:{type:'string'},limit:{type:'number'},tags:{type:'array',items:{type:'string'}}},required:['path','limit','tags']}}]};
 else if(m.method==='tools/call')result={content:[{type:'text',text:JSON.stringify(m.params.arguments)}]};else result={};
 process.stdout.write(JSON.stringify({jsonrpc:'2.0',id:m.id,result})+'\n');
}
