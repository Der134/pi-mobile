import json
from pathlib import Path
p=Path(__file__).resolve().parent
for n in ['', '2', '3', '4']:
 f=p/('lens-engine'+n+'-events.stdout')
 if not f.exists():continue
 print('\nRUN',n or '1')
 for line in f.read_text(encoding='utf8',errors='replace').splitlines():
  try:o=json.loads(line)
  except Exception: continue
  if o.get('type')=='tool_result':
   d=o['data']; t=' '.join(x.get('text','') for x in d.get('content',[]))[:260]
   print(d.get('toolName'), 'error=',d.get('isError'),'details=',str(d.get('details'))[:350], 'text=',repr(t))
  elif o.get('type') in ('agent_end','fixture-restore','blocked','error'): print(o.get('type'),str(o.get('data'))[:300])
