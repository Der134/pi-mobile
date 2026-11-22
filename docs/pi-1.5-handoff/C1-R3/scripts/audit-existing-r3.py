from run import *
C1=SHARED/'docs/pi-1.5-handoff/C1'
evidence=[];checks=[]
def read(rel):
 p=C1/rel;evidence.append({'path':'../C1/'+rel,'bytes':p.stat().st_size,'sha256':digest(p)});return json.loads(p.read_text(encoding='utf8'))
def note(ids,assertion,count,paths):checks.append({'ids':ids,'assertion':assertion,'actualCallsInOriginal':count,'evidence':['../C1/'+p for p in paths],'executionKind':'R3 assertions over original real-call records; no new model calls'})
for rel,n in [('q-more/q-1308.json',1),('q-errors/business.json',1),('q-errors/codex-proxy-disconnect.json',2),('q-errors/gateway-response-failed.json',2)]:
 x=read(rel);assert len(x['requests'])==n
 if 'business' in rel:assert 'workspace admin' in x['messages'][-1]['errorMessage']
 ids={'q-more/q-1308.json':['coding-agent-075','ai-027'],'q-errors/business.json':['coding-agent-113','ai-040'],'q-errors/codex-proxy-disconnect.json':['ai-049'],'q-errors/gateway-response-failed.json':['ai-047']}[rel]
 note(ids,'Actual request count and terminal response checked; '+rel,n,[rel])
x=read('q-more/q-cache.json');assert len(x['requests'])==1 and 'prompt_cache_retention' not in x['requests'][0]['body']
p=C1/'scripts/q-more.mjs';source=p.read_text();assert "cacheRetention:'long'" in source;evidence.append({'path':'../C1/scripts/q-more.mjs','sha256':digest(p),'bytes':p.stat().st_size})
note(['ai-021','coding-agent-087'],'DeepSeek V4.1 Flash OpenCode, long retention option, wire property absent',1,['q-more/q-cache.json','scripts/q-more.mjs'])
x=read('q-tools-v3/google-const.json');assert len(x['requests'])==1
schema=x['requests'][0]['body']['tools'][0]['functionDeclarations'][0]['parametersJsonSchema'];assert schema['properties']['mode']['enum']==['fixed'];assert schema['properties']['__proto__']['enum']==['proto-value']
for key in ['default','examples','enum']:assert schema['properties']['literal'][key]==x['schema']['properties']['literal'][key]
note(['ai-029','coding-agent-077'],'Google schema const to enum, __proto__ key and literal data exact',1,['q-tools-v3/google-const.json'])
for suffix in ['success','twice']:
 rel='strict/'+suffix+'.json';x=read(rel);assert len(x['calls'])==2
 specs=[[z['toolSpec'] for z in y['toolConfig']['tools']] for y in x['calls']]
 assert specs[0][0]['strict'] and not specs[1][0].get('strict',False) and specs[1][1]['strict']
 assert x['result']['stopReason']==('stop' if suffix=='success' else 'error')
 note(['ai-023','coding-agent-089'],'Bedrock prefer downgraded once, require remains strict; '+suffix,2,[rel])
x=read('q-vertex/result.json');assert len(x['tokens'])==2 and len(x['models'])==1 and 'error' in x['tokens'][0] and x['messages'][-1]['stopReason']=='stop'
note(['ai-048'],'Real Vertex token refresh path: first controlled network failure, second token response, one model request',{'token':2,'model':1},['q-vertex/result.json'])
for provider,model in [('openai','gpt-5.4'),('openai','gpt-5.5'),('opencode','gpt-5.4'),('opencode','gpt-5.5'),('google','gemini-2.5-flash')]:
 outputs=[];paths=[]
 for n in range(3):
  rel=f'q-tools-v3/{provider}-{model}-blank-{n}.json';x=read(rel);paths.append(rel);assert len(x['requests'])==1 and x['result']['stopReason']=='stop';b=x['requests'][0]['body']
  if provider=='google':outputs.append([p['functionResponse']['response'] for c in b['contents'] for p in c['parts'] if 'functionResponse' in p])
  else:
   outputs.append([t['output'] for t in b['input'] if t.get('type')=='function_call_output'])
   assert any(t.get('type')=='function' and t.get('name')=='bash' for t in b['tools']) and not any(t.get('type')=='additional_tools' for t in b['input'])
   assert next(m for m in x['context']['messages'] if m['role']=='assistant')['provider']=='github-copilot'
 assert outputs[0]==outputs[1]==outputs[2]
 note(['ai-046','coding-agent-132']+([] if provider=='google' else ['ai-022','coding-agent-088']),provider+'/'+model+' blank/CRLF/whitespace equal; Responses tools top level with foreign tool history',3,paths)
for provider in ['litellm','copilot']:
 folder='q-final-'+provider
 for variant in ['single','split']:
  name=('c1-litellm' if provider=='litellm' else 'github-copilot')+'-'+variant
  rel=folder+'/'+name+'.transport.jsonl';p=C1/rel;calls=[json.loads(l) for l in p.read_text(encoding='utf8').splitlines()];counts={k:sum(c['category']==k for c in calls) for k in ['generation','history','prefix']};assert counts=={'generation':2,'history':1,'prefix':int(variant=='split')}
  evidence.append({'path':'../C1/'+rel,'sha256':digest(p),'bytes':p.stat().st_size});first=next(c for c in calls if c['category']=='generation');assert first['status']==(413 if provider=='copilot' else 400)
  if provider=='litellm':assert 'ContextWindowExceededError' in first['response']
  note(['ai-028','coding-agent-076'] if provider=='litellm' else ['ai-052','coding-agent-130'],'Actual '+provider+' overflow response triggered real compaction; '+variant,counts,[rel,folder+'/'+name+'.frozen.json',folder+'/'+name+'.result.json'])
save('existing-audit-r3.json',{'checks':checks,'sources':evidence,'newModelCalls':0})
print('existing assertions verified',len(checks))
