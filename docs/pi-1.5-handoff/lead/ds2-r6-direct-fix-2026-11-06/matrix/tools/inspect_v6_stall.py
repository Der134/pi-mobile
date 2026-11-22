from pathlib import Path
import json
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
for name in ['lens-v6-stall-1793975169745930700.json']:
 p=root/name
 print('FILE',p,'exists',p.exists())
 if p.exists():
  d=json.loads(p.read_text(encoding='utf8'))
  print(json.dumps(d,ensure_ascii=False,indent=2)[-12000:])
