
import zipfile, sys, time, hashlib, json
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537')
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
dest = ROOT/'repo'
zf = zipfile.ZipFile(ZIP)
t0=time.time(); n=0; total=0
for i in zf.infolist():
    if i.is_dir(): continue
    data = zf.read(i.filename)
    out = dest/i.filename
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    n+=1; total+=len(data)
rep={'zip':str(ZIP),'dest':str(dest),'files':n,'bytes':total,'seconds':round(time.time()-t0,2),
     'purpose':'extract full candidate source under my own D task root for probe runs'}
(ROOT/'checks'/'EXTRACT-R1.json').write_text(json.dumps(rep,ensure_ascii=False,indent=1),encoding='utf-8')
print(json.dumps(rep,ensure_ascii=False))
