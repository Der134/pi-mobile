from run import *
results=[]
for folder in ['a','a-v2','a-image','a-fresh']:
 for r in json.loads((OUT/folder/'summary.json').read_text()):
  item={'folder':folder,'case':r['name'],'mode':r['mode'],'counts':r['frameCounts'],'terminal':r['terminal'],'clientPending':r['pending'],'state':r['state']}
  assert item['counts'].get('agent_settled')==1 and item['counts'].get('agent_end')==1
  assert item['counts'].get('tool_execution_end',0)==(1 if r['mode'] in ['success','abort-tool'] else 0)
  assert not item['state']['data']['isStreaming']
  assert any(e['type']=='message_end' and e.get('role')=='assistant' for e in item['terminal'])
  if r['mode']=='success':assert any(e['type']=='message_end' and e.get('role')=='toolResult' for e in item['terminal'])
  results.append(item)
save('TERMINAL-VERIFICATION.json',{'runs':len(results),'assertions':'agent_end=1, agent_settled=1, mode-appropriate tool_execution_end, assistant message_end, success toolResult message_end, isStreaming=false, own client pending=0 (checked by harness)','results':results})
print('terminal checks',len(results))
