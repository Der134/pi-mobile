import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {beginSession} from './w4-rpc.mjs';
const root = process.env.W4_ROOT;
const mode = process.argv[2];
assert.ok(['foreground','complete','stop'].includes(mode));
const start = Date.now();
const script = [{toolCall:{name:'subagent',arguments:{agent:'probe',task:'Reply W4-CHILD-OK.',async:mode!=='foreground'}}},{text:'parent done'}];
const scriptPath=path.join(root,'script.json');
fs.writeFileSync(scriptPath,JSON.stringify(script));
const s=beginSession({env:{...(mode==='stop'?{W4_PROBE_STOP:'1'}:{}),W4_FAUX_SCRIPT_FILE:scriptPath,TMP:path.join(root,'tmp'),TEMP:path.join(root,'tmp'),TMPDIR:path.join(root,'tmp'),PI_SUBAGENTS_TEMP_ROOT:path.join(root,'tmp','subagents')}});
let result, problem;
try {
  assert.equal((await s.request({type:'get_available_models'},90000)).success,true);
  assert.equal((await s.request({type:'set_model',provider:'w4faux',modelId:'w4-model'},90000)).success,true);
  assert.equal((await s.request({type:'prompt',message:'Run the probe.'},90000)).success,true);
  const tool=await s.waitFor(x=>x.type==='tool_execution_end'&&x.toolName==='subagent',120000);
  assert.ok(tool && !tool.isError,JSON.stringify(tool));
  fs.writeFileSync(path.join(root,'logs',mode+'-tool.json'),JSON.stringify(tool,null,2));
  if(mode==='foreground') assert.ok(JSON.stringify(tool).includes('W4-CHILD-OK'));
  else {
    const d=tool.result.details;
    assert.ok(d.runId && d.asyncDir);
    const statusPath=path.join(d.asyncDir,'status.json');
    let state, stopSent=false;
    for(let i=0;i<240;i++){
      if(fs.existsSync(statusPath)) {
        state=JSON.parse(fs.readFileSync(statusPath,'utf8'));
        if(mode==='stop' && state.state==='running' && !stopSent && i>=10) {
          const response=await s.request({type:'prompt',message:'/subagents-stop '+d.runId},90000);
          fs.writeFileSync(path.join(root,'logs','stop-response.json'),JSON.stringify(response,null,2));
          stopSent=true;
        }
        if(!['queued','running'].includes(state.state)) break;
      }
      await s.sleep(500);
    }
    if(mode==='stop') assert.ok(stopSent,'run was never stopped while running');
    assert.equal(state?.state,mode==='stop'?'stopped':'complete',JSON.stringify(state));
    const terminal=path.join(d.asyncDir,'process-terminal.json');
    for(let i=0;i<60&&!fs.existsSync(terminal);i++) await s.sleep(500);
    assert.ok(fs.existsSync(terminal),'missing process terminal');
    fs.cpSync(d.asyncDir,path.join(root,'logs',mode+'-run'),{recursive:true});
    result={runId:d.runId,state:state.state,terminal:JSON.parse(fs.readFileSync(terminal,'utf8'))};
  }
  await s.sleep(2000);
} catch(e) {problem=String(e?.stack || e);}
const close=await s.finish(path.join(root,'logs',mode+'-raw.json'));
const starts=s.transcript.filter(e=>e.dir==='out'&&e.obj.type==='tool_execution_start'&&e.obj.toolName==='subagent');
const ends=s.transcript.filter(e=>e.dir==='out'&&e.obj.type==='tool_execution_end'&&e.obj.toolName==='subagent');
const summary={mode,start,end:Date.now(),parentPid:s.proc.pid,parentExit:close.exit,starts:starts.length,ends:ends.length,result,problem};
fs.writeFileSync(path.join(root,'logs',mode+'-summary.json'),JSON.stringify(summary,null,2));
console.log(JSON.stringify(summary));
assert.equal(problem,undefined);
assert.equal(starts.length,1);
assert.equal(ends.length,1);
assert.equal(close.exit?.code,0);
