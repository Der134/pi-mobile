from pathlib import Path
import json,hashlib
p=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-v6-raw/1793975403174758500-ed4cec2af17a430c9a5e30aa9886141e.jsonl')
b=p.read_bytes(); print('bytes',len(b),'sha256',hashlib.sha256(b).hexdigest(),'ends newline',b.endswith(b'\n'))
rows=[json.loads(l) for l in b.splitlines() if l.strip()]
print('rows',len(rows),'types',sorted({str(r.get('type',r.get('event',r.get('kind')))) for r in rows}))
for i,r in enumerate(rows):
 kind=r.get('type',r.get('event',r.get('kind')))
 data=r.get('data',{})
 if not isinstance(data,dict): data={}
 print(json.dumps({'line':i+1,'kind':kind,'rowKeys':sorted(r),'dataKeys':sorted(data),'tool':data.get('toolName'),'callId':data.get('callId'),'isError':data.get('isError'),'phase':data.get('phase'),'ok':data.get('ok'),'reason':data.get('reason'),'pid':data.get('pid'),'trusted':data.get('trusted'),'cwd':data.get('cwd'),'toolCount':data.get('toolCount')},ensure_ascii=True))
print('identities', len({r.get('run_id') for r in rows}),len({r.get('nonce') for r in rows}),len({r.get('series_id') for r in rows}),'seqContinuous', [r.get('seq') for r in rows]==list(range(1,len(rows)+1)))
tools=[r['data'] for r in rows if r.get('type')=='tool_result']
print('uniqueTools',len({x.get('toolName') for x in tools}), sorted({x.get('toolName') for x in tools}))
for x in tools:
 if x.get('isError') or x.get('toolName') in ['lens_diagnostics','ast_grep_replace','project_report']:
  print(json.dumps({k:(str(x.get(k))[:400] if k=='contentText' else x.get(k)) for k in ['callId','toolName','isError','confirmed','blockingCount','advisoryCount','apply','shaBefore','shaAfter','contentText']},ensure_ascii=True))
