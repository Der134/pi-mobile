from run import *
import re
p=SHARED/'docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md';prior={r['id'] for r in json.loads((OUT/'W0-REQUIREMENTS.json').read_text())};missing=[]
for i,l in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
 m=re.match(r'\| ([a-z][a-z0-9-]*-\d+)<br>',l)
 if m and re.search(r'P-(?:A|E|C|F|I|Q)(?:[；/ |]|$)',l) and m[1] not in prior:missing.append((i,m[1]))
print(missing)
