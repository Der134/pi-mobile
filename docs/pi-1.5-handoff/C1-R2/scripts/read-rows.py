from run import *
import re
rows=json.loads((SHARED/'docs/pi-1.5-handoff/C1/COVERAGE-ROWS.json').read_text())
for r in rows:
 print(r['id']+' | '+r['status']+' | '+re.sub(r'\[原文\].*','',r['requirement']).replace('<br>',' ')[:500])
