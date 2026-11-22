from run import *
import re
patterns={'sk-token':re.compile(r'sk-[A-Za-z0-9_-]{16,}'),'bearer':re.compile(r'Bearer\s+([A-Za-z0-9._~-]{8,})',re.I),'credential-field':re.compile(r'"(?:apiKey|api_key|access_token|refresh_token|client_secret|password)"\s*:\s*"([^"\n]+)"',re.I)}
findings=[];scanned=0
for p in OUT.rglob('*'):
 if not p.is_file() or p.suffix.lower() not in ['.json','.jsonl','.stdout','.stderr','.md','.mjs','.ts','.mts','.py']:continue
 scanned+=1
 with p.open('r',encoding='utf-8-sig',errors='replace') as f:
  for line,text in enumerate(f,1):
   for category,pattern in patterns.items():
    for m in pattern.finditer(text):
     value=m.group(1) if m.lastindex else m.group(0)
     approved=bool(re.search(r'fake|C1[-_]|REDACTED|EXAMPLE|your[_ -]|placeholder|test[_-]|\$|<|\\|^\.\.?/',value,re.I))
     findings.append({'path':p.relative_to(OUT).as_posix(),'line':line,'category':category,'valueSha256':hashlib.sha256(value.encode()).hexdigest(),'fakeOrPlaceholder':approved})
save('PRIVACY-SCAN.json',{'scannedTextFiles':scanned,'patterns':list(patterns),'findings':findings,'unexpected':[x for x in findings if not x['fakeOrPlaceholder']],'scope':'text evidence and scripts; public source/npm archives separately fixed by upstream SHA; no user auth files accessed'})
print('scanned',scanned,'matches',len(findings),'review',len([x for x in findings if not x['fakeOrPlaceholder']]))
