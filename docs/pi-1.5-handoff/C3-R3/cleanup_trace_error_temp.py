import pathlib,json,hashlib,shutil,os,sys
out=pathlib.Path(__file__).parent
if len(sys.argv)!=2 or sys.argv[1] not in ('phone-c1-success','phone-c1-scroll','phone-c1-owned','phone-c1-trace-success','phone-c1-trace-error'):raise SystemExit('unknown case')
case=out/sys.argv[1];target=pathlib.Path((case/'temporary-path.txt').read_text()).resolve()
result={'path':str(target),'status':'retained'}
try:
 if target.parent!=pathlib.Path(os.environ['TEMP']).resolve() or not target.name.startswith('pipocket-C3-R3-device-'):raise RuntimeError('boundary')
 apk=out/'pipocket-C3-R3-trace-debug.apk'
 expected=json.loads((out/'trace-apk-binding.json').read_text())['sha256']
 if hashlib.sha256(apk.read_bytes()).hexdigest()!=expected:raise RuntimeError('archive APK mismatch')
 files=[p for p in target.rglob('*') if p.is_file()]
 for p in files:
  if p.parent!=target or p.name!='installed-base.apk' or hashlib.sha256(p.read_bytes()).hexdigest()!=expected:raise RuntimeError('unexpected temp file')
 shutil.rmtree(target);result.update(status='removed',apk_sha256=expected)
except Exception as e:result['error']=repr(e)
(case/'cleanup-temp.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps(result))
if result['status']!='removed':raise SystemExit(1)
