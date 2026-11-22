from run import *
import re
p=SHARED/'docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md';rows=[]
for n,l in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
 if re.match(r'\| (coding-agent|ai|codemode|mcp)-\d+',l) and re.search(r'P-(?:A|E|C|F|I|Q)(?:[；/ |]|$)',l):
  parts=l.split(' | ');identifier=parts[0].lstrip('| ').split('<br>')[0];rows.append({'id':identifier,'line':n,'original':l,'requirement':parts[1],'probe':parts[-1].rstrip('| ')})
save('W0-REQUIREMENTS.json',rows)
print('rows',len(rows))
for r in rows:
 if 'P-Q' in r['probe']:print(r['id'],re.sub(r'\[原文\].*','',r['requirement'])[:245])
