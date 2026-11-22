from pathlib import Path
import json,hashlib
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-v6-raw')
for name in ['spawn-processes-1793976303211500800.json','spawn-1793976253304295300-1ae8dfc0170f43b59ae227b7df0a9128.jsonl','1793976266684083600-4cd79f93b7bf4f8ab43a1d44d7c1fc3d.jsonl','SPAWN-RUN-PREPARE.json']:
 p=root/name; b=p.read_bytes(); print('\nFILE',name,len(b),hashlib.sha256(b).hexdigest())
 if name.endswith('.jsonl'):
  for row in b.splitlines():
   v=json.loads(row)
   if 'method' in v or v.get('type') in ('fixture_start','session_start','model_selected','tool_result','phase_end','fixture_final','error','blocked'):
    if 'method' in v: print(json.dumps(v,ensure_ascii=True))
    else: print(json.dumps({k:v.get(k) for k in ('seq','type','at','run_id','nonce')}))
 else:
  d=json.loads(b)
  if name=='SPAWN-RUN-PREPARE.json': print(json.dumps(d,ensure_ascii=True,indent=2)[:6000])
  else:
   print(json.dumps(d,ensure_ascii=True,indent=2)[:6500])
