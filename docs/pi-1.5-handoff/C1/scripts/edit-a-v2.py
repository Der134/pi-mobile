from run import *
p=ROOT/'a.mjs';s=p.read_text(encoding='utf-8');shutil.copyfile(p,OUT/'a-v1-script.mjs')
s=s.replace("'delivery','a'","'delivery','a-v2'")
s=s.replace("for(const version of ['130','150']){","for(const version of ['130','150'])for(let trial=1;trial<=5;trial++){")
s=s.replace("'a-'+version","'a-v2-'+version+'-'+trial")
s=s.replace("version+'.launch'","version+'-'+trial+'.launch'").replace("version+'.stderr'","version+'-'+trial+'.stderr'").replace("version+'.exit'","version+'-'+trial+'.exit'")
a=s.index(' const runs=[];');b=s.index(' for(const run of runs){',a)
s=s[:a]+" const runs=[{bytes:500*1024,chunk:4096,repeat:trial,mode:'success'},{bytes:500*1024,chunk:4096,repeat:trial,mode:'abort-stream'}];\n"+s[b:]
s=s.replace("if(!res.write(bytes.subarray(i,end)))await Promise.race([once(res,'drain'),once(res,'close')]);","if(!res.write(bytes.subarray(i,end)))await new Promise(resolve=>{const done=()=>{res.off('drain',done);res.off('close',done);resolve();};res.once('drain',done);res.once('close',done);});if(c.mode==='abort-stream')await sleep(2);")
s=s.replace("if(e.type==='tool_execution_update'&&current.mode==='abort-tool'&&!current.abortSent)","if(((e.type==='tool_execution_update'&&current.mode==='abort-tool')||(e.type==='message_update'&&e.assistantMessageEvent?.type==='toolcall_delta'&&current.mode==='abort-stream'))&&!current.abortSent)")
s=s.replace("if(run.mode!=='interrupt')assert(result.argsEqual);","if(run.mode==='success')assert(result.argsEqual);if(run.mode==='abort-stream'){assert(current.abortSent);assert.equal(current.frameCounts.tool_execution_start??0,0);}")
s=s.replace("'process lifetime peak sampled after this case'","run.mode==='success'?'fresh engine process peak for this case':'same trial process peak after preceding success'")
(ROOT/'a-v2.mjs').write_text(s,encoding='utf-8')
