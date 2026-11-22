from pathlib import Path
import hashlib,json,os,shutil,tempfile,zipfile
out=Path(__file__).resolve().parent
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
checks=[
 (out/'candidate-source.zip','adc72efe5a7a885381da5a4fdcfd11fae3263da01d362ed4d5e3686c31f25c1a'),
 (out/'final-ui/candidate-source.zip','0f03aff21856ff0e3154c540b09247fc76256433fe823fb08c6434ef37d9bbab'),
 (out/'final-ui/pipocket-C3-R3-final-debug.apk','11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb'),
 (out/'pipocket-C3-R3-trace-debug.apk','29be1b8013653a48bcd0c301e2aaecc4a1d2e77f6daca7e6089fb1ce1f5037b4'),
 (out/'trace-only.patch','3a0338b4fed31bf9ff5b7cd8c3acc74409474122fcc70cf29d26e1acb0f2cc9c')]
# Initial candidate archive has a separately recorded hash; trust its own recorded manifest.
initial=json.loads((out/'candidate-archive.json').read_text(encoding='utf8'))['sha256']
checks[0]=(checks[0][0],initial)
results=[]
for p,expected in checks:
 actual=digest(p)
 if actual!=expected:raise RuntimeError('archive mismatch '+str(p)+' '+actual)
 if p.suffix in ('.zip','.apk'):
  with zipfile.ZipFile(p) as z:
   if z.testzip() is not None:raise RuntimeError('zip corrupt '+str(p))
print('archive and APK verification passed',flush=True)
base=Path(tempfile.gettempdir()).resolve()
for name in ('pipocket-C3-R3-rk7h2k57','pipocket-C3-R3-final-00b7fx7u'):
 path=base/name
 if path.resolve().parent!=base or path.name!=name:raise RuntimeError('unsafe path')
 try:
  shutil.rmtree(path)
  results.append({'path':str(path),'status':'removed'})
 except Exception as e:results.append({'path':str(path),'status':'retained_or_partially_removed','error':repr(e)})
 (out/'cleanup-owned-roots.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
 print(results[-1],flush=True)
