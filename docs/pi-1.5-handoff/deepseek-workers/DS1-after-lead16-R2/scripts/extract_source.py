
import zipfile, json, time
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754')
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
import hashlib
h=hashlib.sha256()
with open(ZIP,'rb') as f:
    for c in iter(lambda: f.read(1<<20), b''): h.update(c)
zf=zipfile.ZipFile(ZIP); t0=time.time(); n=0; total=0
for i in zf.infolist():
    if i.is_dir(): continue
    d=zf.read(i.filename); o=ROOT/'repo'/i.filename; o.parent.mkdir(parents=True, exist_ok=True); o.write_bytes(d); n+=1; total+=len(d)
rep={'zip':str(ZIP).replace('\\','/'),'sha256':h.hexdigest(),'bytes':ZIP.stat().st_size,'members':len(zf.infolist()),
     'extractedFiles':n,'extractedBytes':total,'seconds':round(time.time()-t0,2),'testzip':zf.testzip()}
(ROOT/'checks'/'EXTRACT-R2.json').write_text(json.dumps(rep,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps(rep,ensure_ascii=False))
