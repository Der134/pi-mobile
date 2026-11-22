from init import *
import re
node=pathlib.Path(shutil.which('node'));chrome=pathlib.Path('C:/Program Files/Google/Chrome/Application/chrome.exe');runtime=[]
for p in [node,chrome]:runtime.append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)})
save('RUNTIME.json',{'nodeVersion':json.loads((out/'PREFLIGHT.json').read_text())['node'],'hostPlatform':'win32','hostArch':'x64','executables':runtime,'engineArchiveSha256':sha(handoff/'W3/candidate/app/assets/engine/pi.tgz'),'officialArchiveSha256':sha(handoff/'C1-R4/archives/pi-official.tgz'),'scope':'host probes; Android library process/ABI not executed'})
patterns={'sk-token':re.compile(r'(?<![A-Za-z])sk-[A-Za-z0-9_-]{16,}'),'bearer':re.compile(r'Bearer\s+([A-Za-z0-9._~-]{8,})',re.I),'credential-field':re.compile(r'"(?:apiKey|api_key|access_token|refresh_token|client_secret|password)"\s*:\s*"([^"\n]+)"',re.I)}
findings=[];scanned=0
for p in out.rglob('*'):
 if not p.is_file() or p.suffix.lower() not in ['.json','.mjs','.py','.md','.stdout','.stderr','.html','.txt']:continue
 scanned+=1
 for line,text in enumerate(p.read_text(encoding='utf-8-sig',errors='replace').splitlines(),1):
  for kind,pattern in patterns.items():
   for m in pattern.finditer(text):
    value=m.group(1) if m.lastindex else m.group(0);allowed=bool(re.search(r'FAKE|REDACTED|EXAMPLE|C1[-_]|\$|<',value,re.I));findings.append({'path':p.relative_to(out).as_posix(),'line':line,'kind':kind,'sha256':hashlib.sha256(value.encode()).hexdigest(),'fakeOrPlaceholder':allowed})
save('PRIVACY.json',{'classification':'FACT','textFiles':scanned,'findings':findings,'unexpected':[x for x in findings if not x['fakeOrPlaceholder']],'noUserCredentialFilesRead':True});print('privacy findings',len(findings),'review',sum(not x['fakeOrPlaceholder'] for x in findings))
