from run import *
p=ROOT/'q.mjs';shutil.copyfile(p,OUT/'q-v2-script.mjs');s=p.read_text(encoding='utf-8').replace("'delivery','q-v2'","'delivery','q-v3'").replace("'q-v2-'+name","'q-v3-'+name")
a=s.index('  // Project the exact');b=s.index('  const frozen=',a)
s=s[:a]+'''  const preInput=path.join(out,name+'.preflight-input.jsonl');fs.copyFileSync(fixture,preInput);
  const pre=await setup(name+'-preflight',provider,baseSettings,preInput);
  const error=provider==='github-copilot'?{status:413,body:{error:{message:'failed to parse request',type:'invalid_request_error'}}}:{status:400,body:{error:{message:'litellm.ContextWindowExceededError: context window exceeded',type:'context_length_exceeded'}}};
  active={name:name+'-preflight',requests:[],error};await pre.session.prompt('W0-REQUEST');await pre.session.waitForIdle();
  const failure=pre.session.messages.at(-1);assert.equal(failure.stopReason,'error');
  pre.session._omitRecoveryAttempt(failure); // Execute the engine's own recovery projection, do not reimplement it.
  const branch=pre.manager.getBranch();save(name+'.preflight',{branch,requests:active.requests,events:pre.events});
  let prepared;for(let k=1;k<=4000;k++){const p=prepareCompaction(branch,{...settings.compaction,keepRecentTokens:k});if(p&&p.isSplitTurn===split&&p.messagesToSummarize.length>0&&(split?p.turnPrefixMessages.length>0:p.turnPrefixMessages.length===0)){settings.compaction.keepRecentTokens=k;prepared=p;break;}}
  assert(prepared,'no matching preparation');pre.session.dispose();
  const t=await setup(name,provider,settings,input);
''' +s[b:]
s=s.replace('preparation:e.preparation','preparation:e.preparation,branchEntries:e.branchEntries')
s=s.replace('usage,expected:',"usage,responsePlan:{error,success:sse('C1-OK',t.model.id)},expected:")
s=s.replace("t.session.dispose();results.push", "t.session.dispose();assert.deepEqual(counts,frozen.expected);assert.equal(t.observed.length,1);assert.equal(t.observed[0].preparation.isSplitTurn,split);assert.equal(t.observed[0].preparation.messagesToSummarize.length,prepared.messagesToSummarize.length);assert.equal(t.observed[0].preparation.turnPrefixMessages.length,prepared.turnPrefixMessages.length);results.push")
p.write_text(s,encoding='utf-8')
