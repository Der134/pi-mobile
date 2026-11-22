import pathlib,hashlib,json,shutil,os
out=pathlib.Path(__file__).parent
case=out/'phone-case-trust-fixed'
target=pathlib.Path((case/'temporary-path.txt').read_text().strip()).resolve()
entry={'target':str(target),'status':'retained'}
try:
 if target.parent!=pathlib.Path(os.environ['TEMP']).resolve() or not target.name.startswith('pipocket-C3-device-diagnostic-'):raise RuntimeError('invalid root')
 files=[x for x in target.rglob('*') if x.is_file()]
 if any(x.name!='phone-installed-base.apk' or x.parent!=target for x in files):raise RuntimeError('unexpected files')
 expected=hashlib.sha256((out/'pipocket-C3-local-debug.apk').read_bytes()).hexdigest()
 for x in files:
  if hashlib.sha256(x.read_bytes()).hexdigest()!=expected:raise RuntimeError('installed copy differs')
 shutil.rmtree(target)
 entry.update(status='removed',installed_apk_sha256=expected)
except Exception as e:entry['error']=repr(e)
(case/'cleanup-temp.json').write_text(json.dumps(entry,indent=2),encoding='utf8')
print(json.dumps(entry))
if entry['status']!='removed':raise SystemExit(1)
