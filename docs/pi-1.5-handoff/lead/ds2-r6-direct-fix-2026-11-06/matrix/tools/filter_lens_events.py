#!/usr/bin/env python3
import json,re
from pathlib import Path
p=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/checks/LENS-EVENT-HANDLERS.json')
x=json.loads(p.read_text(encoding='utf8'))
for file in x['files']:
    if not file['file'].endswith('/dist/index.js'):continue
    for hit in file['hits']:
        lines=hit['context'].splitlines()
        hits=[i for i,line in enumerate(lines) if re.search(r'\.on\([\x22\x27](session_start|model_select)[\x22\x27]',line)]
        if hits:
            i=hits[0]
            print('line',hit['line'],'\n'+'\n'.join(lines[max(0,i-2):min(len(lines),i+25)]))
