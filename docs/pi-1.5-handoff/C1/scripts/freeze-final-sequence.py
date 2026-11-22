from run import *
for old,new in [('q-oauth-v2','q-final-copilot'),('q-litellm-v2','q-final-litellm')]:
 s=(ROOT/(old+'.mjs')).read_text(encoding='utf-8').replace("'"+old+"'","'"+new+"'").replace("'"+old+"-'","'"+new+"-'")
 s=s.replace("save(name+'.frozen',frozen);", """frozen.responseSequence=[{category:'generation',status:error.status,response:JSON.stringify(error.body)},{category:'history',status:200,response:sse('history-C1-OK',t.model.id)},...(split?[{category:'prefix',status:200,response:sse('prefix-C1-OK',t.model.id)}]:[]),{category:'generation',status:200,response:sse('generation-C1-OK',t.model.id)}];delete frozen.responsePlan;frozen.preflightExcludedFromMainCount={seedModelRequests:2,projectionFailureProbeRequests:1,explanation:'Explicit preparatory calls; separately retained, never omitted from total experiment accounting'};save(name+'.frozen',frozen);""")
 s=s.replace("assert.deepEqual(counts,frozen.expected);", "assert.deepEqual(counts,frozen.expected);assert.deepEqual(active.requests.map(({category,status,response})=>({category,status,response})),frozen.responseSequence);")
 (ROOT/(new+'.mjs')).write_text(s,encoding='utf-8')
