from pathlib import Path
import zipfile,tarfile,io,hashlib,json
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
apk=root/'spawn-diagnostic-build/pipocket-spawn-diagnostic-debug.apk'
patterns=[(146475,460),(146480,279),(146485,559),(146485,3192),(146485,2890),(146540,7096),(146552,1821),(147283,3575)]
sha=lambda b:hashlib.sha256(b).hexdigest()
results={}
with zipfile.ZipFile(apk) as z:
 for name in z.namelist():
  if name.endswith(('/npm.tgz','/lens-assets.tgz')):
   payload=z.read(name); sub=[]
   with tarfile.open(fileobj=io.BytesIO(payload),mode='r:gz') as t:
    for m in t:
     if m.isfile() and (m.name.endswith('/pi-lens/dist/index.js') or m.name.endswith('/pi-lens/package.json')):
      b=t.extractfile(m).read(); o={'member':m.name,'sha256':sha(b),'bytes':len(b)}
      if m.name.endswith('/dist/index.js'):
       lines=b.decode('utf8').splitlines();o['lineCount']=len(lines)
       for line,col in patterns:
        if line<=len(lines):
         s=lines[line-1];o[f'L{line}C{col}']={'lineLength':len(s),'excerpt':s[max(0,col-200):min(len(s),col+180)]}
      else:
       j=json.loads(b);o['version']=j.get('version');o['main']=j.get('main');o['exports']=j.get('exports')
      sub.append(o)
   results[name]={'archiveSha256':sha(payload),'archiveBytes':len(payload),'matches':sub}
print(json.dumps(results,ensure_ascii=True,indent=2))
out=root/'matrix/ASSET-LENS-IDENTITY.json'; assert not out.exists();out.write_text(json.dumps(results,ensure_ascii=True,indent=2)+'\n',encoding='utf8')
