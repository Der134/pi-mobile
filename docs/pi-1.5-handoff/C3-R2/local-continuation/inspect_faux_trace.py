import pathlib,json
p=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\faux-complete\complete-raw.json')
x=json.loads(p.read_text(encoding='utf8'))
for i,e in enumerate(x['transcript']):
 obj=e.get('obj') or {}; typ=obj.get('type')
 if typ in ('message_start','message_end','agent_start','agent_end','turn_start','turn_end','tool_execution_start','tool_execution_end'):
  m=obj.get('message') or {}
  print(i,typ,'role',m.get('role'),'stop',m.get('stopReason'),'err',m.get('errorMessage'),'tool',obj.get('toolName'),'content',str(m.get('content',''))[:100])
