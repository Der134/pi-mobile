from pathlib import Path
import json,hashlib
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
p=root/'lens-v6-raw/1793975640442613900-66b1a3c8772f42398661b8ca707157f3.jsonl'
b=p.read_bytes(); rows=[json.loads(l) for l in b.splitlines() if l.strip()]; print('sha',hashlib.sha256(b).hexdigest(),'bytes',len(b),'rows',len(rows),'last',b.endswith(b'\n'))
old=(root/'lens-v6-raw/1793975449305932100-a0843a1117214e78bd4a672633be2046.jsonl').read_bytes(); print('old-prefix',b.startswith(old))
for r in rows:
 d=r.get('data',{}); t=r.get('type');
 print(json.dumps({'seq':r.get('seq'),'at':r.get('at'),'type':t,'data':{k:d.get(k) for k in ['pid','cwd','trusted','source','starttime','node','ppid','uid','initialSha256','ok','toolName','callId','isError','input','confirmed','blockingRules','advisoryRules','shaBefore','shaAfter','sampleSha256','sha256','expectedSha256','phase','toolCount','disposition','reason']},'text':str(d.get('contentText',''))[:220] if d.get('isError') or d.get('toolName') in ('lens_diagnostics','lens_diagnostic_mark') else None},ensure_ascii=True))
q=root/'lens-v6-child-intervention.json'
print('INTERVENTION',q.read_text(encoding='utf8')[-9000:])
