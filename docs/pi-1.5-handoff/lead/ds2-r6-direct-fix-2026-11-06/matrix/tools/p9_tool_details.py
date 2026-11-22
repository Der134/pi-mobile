from pathlib import Path
import json
p=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-v6-raw/1793975640442613900-66b1a3c8772f42398661b8ca707157f3.jsonl')
rows=[json.loads(x) for x in p.read_bytes().splitlines()]
for r in rows:
 if r.get('type')=='tool_result':
  d=r['data'];print(json.dumps({'seq':r['seq'],'id':d['callId'],'tool':d['toolName'],'error':d['isError'],'input':d['input'],'text':str(d.get('contentText',''))[:850]},ensure_ascii=True))
