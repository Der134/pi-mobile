from run import *
s=(ROOT/'protocol-r2.mjs').read_text(encoding='utf-8-sig');head=s[:s.index('const claude=')].replace('protocol-r2-v1','protocol-r2-v2')
head=head.replace("delta:{role:'assistant',content:'C1 done'}", "delta:{role:'assistant',content:'C1 done',...(reported?.c1reasoning?{reasoning_content:'C1 retained reasoning'}:{})}")
start=s.index("for(const [provider,id]of [['kimi-coding'")
end=s.index("for(const [provider,id]of [['openrouter'",start)
kimi="""for(const [provider,id]of [['kimi-coding','k3.1-pro'],['kimi-coding','k3.1-pro-highspeed'],['moonshotai','kimi-k3.1-pro'],['moonshotai','kimi-k3.1-pro-highspeed'],['opencode-go','kimi-k3.1-pro']]){
 const model=runtime.getModel(provider,id);const seed=await call('reasoning-seed-'+provider+'-'+id,model,{messages:[user]},{reasoningEffort:'high'},false,{c1reasoning:true});assert(seed.result.content.some(x=>x.type==='thinking'));
 for(const effort of ['low','high','max']){const context={messages:[user,seed.result,{role:'system',content:'',toolsAdded:[{name:'late_tool',description:'C1 tool',parameters:{type:'object',properties:{}}}],timestamp:3},{...user,timestamp:4}]};const {request}=await call(provider+'-'+id+'-'+effort,model,context,{reasoningEffort:effort});assert.equal(request.body.reasoning_effort,effort);assert(JSON.stringify(request.body).includes('C1 retained reasoning'));assert(JSON.stringify(request.body).includes('late_tool'));}}
"""
(ROOT/'protocol-r2-v2.mjs').write_text(head+kimi+s[end:],encoding='utf-8')
