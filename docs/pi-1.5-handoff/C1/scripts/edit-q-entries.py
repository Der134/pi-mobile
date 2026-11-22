from run import *
for label in ['q-oauth','q-litellm']:
 s=(ROOT/(label+'.mjs')).read_text(encoding='utf-8').replace("'"+label+"'","'"+label+"-v2'").replace("'"+label+"-'","'"+label+"-v2-'")
 target="  const beforeEstimate=estimateProjectedContextTokens(t.manager.buildSessionProjection(),t.manager.getBranch());"
 insert="""  const streamCalls=[];const originalStream=t.session.agent.streamFunction;t.session.agent.streamFunction=(...args)=>{const record={model:args[0],context:args[1],options:{...args[2],apiKey:args[2]?.apiKey?'FAKE-CREDENTIAL-REDACTED':undefined,signal:undefined},entryStack:new Error('C1 actual stream invocation').stack};streamCalls.push(record);fs.appendFileSync(path.join(out,name+'.stream-entries.jsonl'),JSON.stringify(record)+'\\n');return originalStream(...args);};
"""
 assert target in s;s=s.replace(target,insert+target).replace('const final={name,counts,afterEstimate,','const final={name,counts,afterEstimate,streamCalls,')
 (ROOT/(label+'-v2.mjs')).write_text(s,encoding='utf-8')
