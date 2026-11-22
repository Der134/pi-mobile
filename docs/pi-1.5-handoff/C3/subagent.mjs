import fs from "node:fs";
import path from "node:path";
import assert from "node:assert/strict";
import {beginSession} from "./w4-rpc.mjs";
const root=process.env.W4_ROOT;
const mode=process.argv[2] || "complete";
const s=beginSession({env:{...(mode==="stop" ? {W4_PROBE_STOP:"1"} : {}),TMP:root+"/tmp",TEMP:root+"/tmp",TMPDIR:root+"/tmp",PI_SUBAGENTS_TEMP_ROOT:root+"/tmp/pi-subagents-probe", W1_FAUX_SCRIPT:JSON.stringify([{toolCall:{name:"subagent",arguments:{agent:"probe",task:"Reply W4-CHILD-OK.",async:true}}},{text:"parent queued"}])}});
try {
 assert.equal((await s.request({type:"get_available_models"},60000)).success,true);
 assert.equal((await s.request({type:"set_model",provider:"w1faux",modelId:"w1-model"})).success,true);
 assert.equal((await s.request({type:"prompt",message:"Run the probe."})).success,true);
 const tool=await s.waitFor(o=>o.type==="tool_execution_end"&&o.toolName==="subagent",60000);
 assert.ok(tool); assert.ok(!tool.isError, JSON.stringify(tool));
 fs.writeFileSync(root+"/logs/"+mode+"-tool.json",JSON.stringify(tool,null,2));
 const d=tool.result.details;
 const file=path.join(d.asyncDir,"status.json");
 let status;
 for(let i=0;i<120;i++) {
  if(fs.existsSync(file)) {status=JSON.parse(fs.readFileSync(file,"utf8")); if(mode==="stop" && status.state==="running" && i===10) { const stop=await s.request({type:"prompt",message:"/subagents-stop "+d.runId}); fs.writeFileSync(root+"/logs/stop-response.json",JSON.stringify(stop)); } if(!["queued","running"].includes(status.state)) break;}
  await s.sleep(500);
 }
 fs.cpSync(d.asyncDir,root+"/logs/"+mode+"-run",{recursive:true});
 console.log(JSON.stringify({state:status?.state,runId:d.runId,error:status?.error}));
 assert.equal(status?.state,mode==="stop" ? "stopped" : "complete");
 assert.ok(JSON.stringify(status).includes("w1faux"));
} finally {await s.finish(root+"/logs/"+mode+"-raw.json");}
