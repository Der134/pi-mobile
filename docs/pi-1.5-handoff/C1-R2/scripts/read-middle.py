from run import *
import re
rows=json.loads((SHARED/'docs/pi-1.5-handoff/C1/COVERAGE-ROWS.json').read_text())
for r in rows[25:75]:print(r['id'],re.sub(r'\[原文\].*','',r['requirement'])[:650])
