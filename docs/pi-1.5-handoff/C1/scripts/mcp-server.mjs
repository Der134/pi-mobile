import readline from 'node:readline';import fs from 'node:fs';
for await(const line of readline.createInterface({input:process.stdin})){
 const m=JSON.parse(line);fs.appendFileSync(process.env.C1_MARKER,JSON.stringify({time:Date.now(),...m})+'\n');if(m.id===undefined)continue;
 let result;if(m.method==='initialize')result={protocolVersion:m.params.protocolVersion,serverInfo:{name:'C1 local',version:'1'},capabilities:{tools:{}}};
 else if(m.method==='tools/list')result={tools:[{name:'echo',description:'查询中文天气并回显输入',inputSchema:{type:'object',properties:{text:{type:'string'},delay:{type:'integer'}},required:['text']}}]};
 else if(m.method==='tools/call')result={content:[{type:'text',text:JSON.stringify(m.params.arguments)}]};else result={};
 const send=()=>process.stdout.write(JSON.stringify({jsonrpc:'2.0',id:m.id,result})+'\n');
 if(m.method==='tools/call'&&m.params.arguments.delay)setTimeout(send,m.params.arguments.delay);else send();
}
