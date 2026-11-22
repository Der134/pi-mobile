from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-v6-raw/1793975449305932100-a0843a1117214e78bd4a672633be2046.jsonl')
b=p.read_bytes();rows=[json.loads(x) for x in b.splitlines() if x.strip()]
earlier=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-v6-raw/1793975403174758500-ed4cec2af17a430c9a5e30aa9886141e.jsonl').read_bytes()
print('exact earlier prefix',b.startswith(earlier),'runIDs',len({r.get('run_id') for r in rows}),'nonce',len({r.get('nonce') for r in rows}))
print('sha256',hashlib.sha256(b).hexdigest(),'bytes',len(b),'rows',len(rows),'sequence',[r.get('seq') for r in rows]==list(range(1,len(rows)+1)))
for i,r in enumerate(rows):
 d=r.get('data',{})
 if i>=18 or (r['type']=='tool_result' and d.get('toolName') in ('lens_diagnostics','lens_diagnostic_mark','lsp_navigation')):
  keep={k:d.get(k) for k in ['toolName','callId','isError','input','apply','confirmed','blockingCount','advisoryCount','blockingRules','advisoryRules','shaBefore','shaAfter','sampleSha256','phase','reason']}
  keep['contentText']=str(d.get('contentText',''))[:1400]
  print(json.dumps({'seq':r['seq'],'kind':r['type'],'data':keep},ensure_ascii=True))
