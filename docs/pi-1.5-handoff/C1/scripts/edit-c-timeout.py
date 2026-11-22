from run import *
s=(ROOT/'c.mjs').read_text(encoding='utf-8').replace("'c-v3'","'c-timeout'");a=s.index("await probe('direct'");b=s.index("save('config-preserved'",a)
s=s[:a]+'''const timeoutResult=await probe('timeout-queue',[0,1,2].map(i=>({name:'codemode',args:{code:'// @options: {"timeout_ms": 150}\\ntext(await tools.mcp__codemode__echo({text:"timeout-'+i+'",delay:1000}));'}})));
const ends=timeoutResult.events.filter(e=>e.type==='tool_execution_end');assert.equal(ends.length,3);assert(ends.every(e=>e.isError));assert(ends.every(e=>/timeout|timed out|deadline/i.test(JSON.stringify(e.result))));await probe('post-timeout',[{name:'codemode',args:{code:'text("worker recovered");'}}]);
const serverCalls=fs.readFileSync(path.join(out,'codemode.server.jsonl'),'utf8').trim().split('\\n').map(JSON.parse).filter(e=>e.method==='tools/call');save('timeout-queue-evidence',{serverCalls,elapsedMs:timeoutResult.ms,ends});assert.equal(serverCalls.length,2);
'''+s[b:]
s=s.replace("if(name!=='hidden-reject')", "if(name!=='hidden-reject'&&name!=='timeout-queue')");(ROOT/'c-timeout.mjs').write_text(s,encoding='utf-8')
