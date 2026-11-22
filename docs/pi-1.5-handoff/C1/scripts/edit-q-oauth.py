from run import *
s=(ROOT/'q.mjs').read_text(encoding='utf-8');s=s.replace("'q-v3'","'q-oauth'").replace("'q-v3-'","'q-oauth-'")
s=s.replace("['c1-litellm','github-copilot']","['github-copilot']")
s=s.replace("{[provider]:{type:'api_key',key:'C1-FAKE-ONLY'}}","{[provider]:{type:'oauth',access:'C1-FAKE-COPILOT-ACCESS',refresh:'C1-FAKE-REFRESH',expires:Date.now()+86400000,availableModelIds:['gemini-3.8-flash']}}")
s=s.replace("active.requests.push({url,method:init.method,headers,body,category,status,response});","active.requests.push({url,method:init.method,headers,body,category,status,response,callStack:new Error('C1 transport capture').stack});")
s=s.replace("const frozen={inputSha256:","const beforeEstimate=estimateProjectedContextTokens(t.manager.buildSessionProjection(),t.manager.getBranch());const frozen={authPath:'AuthStorage.inMemory oauth -> githubCopilotOAuth.toAuth -> real provider adapter; nonexpired fake access, no refresh/login',beforeEstimate,inputSha256:")
s=s.replace("const final={name,counts,", "const afterEstimate=estimateProjectedContextTokens(t.manager.buildSessionProjection(),t.manager.getBranch());const final={name,counts,afterEstimate,")
s=s.replace("assert.deepEqual(counts,frozen.expected);", "assert.deepEqual(counts,frozen.expected);assert(beforeEstimate.tokens<t.model.contextWindow-settings.compaction.reserveTokens);assert(afterEstimate.tokens<t.model.contextWindow-settings.compaction.reserveTokens);assert.equal(t.events.filter(e=>e.type.includes('retry')).length,0);assert.deepEqual(t.events.filter(e=>e.type==='compaction_start').map(e=>e.reason),['overflow']);")
(ROOT/'q-oauth.mjs').write_text(s,encoding='utf-8')
