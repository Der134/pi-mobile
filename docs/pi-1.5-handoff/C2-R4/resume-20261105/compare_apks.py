import zipfile,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
a=zipfile.ZipFile(p/'app-baseline-debug.apk'); b=zipfile.ZipFile(p/'app-c2-cli-probe-debug.apk')
aa={x.filename:x for x in a.infolist()}; bb={x.filename:x for x in b.infolist()}
added=sorted(bb.keys()-aa.keys()); removed=sorted(aa.keys()-bb.keys())
changed=[]
for k in sorted(aa.keys()&bb.keys()):
 x,y=aa[k],bb[k]
 if (x.CRC,x.file_size,x.compress_size)!=(y.CRC,y.file_size,y.compress_size):
  changed.append({'name':k,'baseline':[x.file_size,x.compress_size,x.CRC],'candidate':[y.file_size,y.compress_size,y.CRC]})
out={'added':[{ 'name':k,'size':bb[k].file_size,'compressed':bb[k].compress_size} for k in added], 'removed':removed,'changed':changed}
(p/'apk-zip-comparison.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps(out,indent=2)[:8000])
