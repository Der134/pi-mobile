import fs from 'node:fs';
import assert from 'node:assert/strict';
import {beginSession} from './w4-rpc.mjs';
const root=process.env.W4_ROOT;
const s=beginSession({env:{TMP:root+'/tmp',TEMP:root+'/tmp',TMPDIR:root+'/tmp',PI_SUBAGENTS_TEMP_ROOT:root+'/tmp/pi-subagents-probe',W1_FAUX_SCRIPT:JSON.stringify([{toolCall:{name:'subagent',arguments:{agent:'probe',task:'Reply W4-CHILD-OK.',async:false}}},{text:'parent done'}])}});
try {
 assert.equal((await s.request({type:'get_available_models'},90000)).success,true);
 assert.equal((await s.request({type:'set_model',provider:'w1faux',modelId:'w1-model'})).success,true);
 assert.equal((await s.request({type:'prompt',message:'Run the probe.'})).success,true);
 const tool=await s.waitFor(o=>o.type==='tool_execution_end'&&o.toolName==='subagent',120000);
 fs.writeFileSync(root+'/logs/foreground-tool.json',JSON.stringify(tool,null,2));
 assert.ok(tool&&!tool.isError,JSON.stringify(tool));
 assert.ok(JSON.stringify(tool).includes('W4-CHILD-OK'));
 console.log(JSON.stringify(tool.result.details));
} finally { await s.finish(root+'/logs/foreground-raw.json'); }
