import pathlib,json,hashlib,zipfile,shutil,os,traceback
out=pathlib.Path(__file__).resolve().parent
target=pathlib.Path((out/'temp-path.txt').read_text().strip()).resolve()
expected=pathlib.Path(r'C:\Users\12648\AppData\Local\Temp\pipocket-C3-local-_94o9h7v').resolve()
system_temp=pathlib.Path(os.environ['TEMP']).resolve()
entry={'target':str(target),'expected':str(expected),'system_temp':str(system_temp),'status':'not-started'}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
try:
 if target!=expected or target.parent!=system_temp or not target.name.startswith('pipocket-C3-local-'):
  raise RuntimeError('temp ownership boundary failed')
 archive=out/'candidate-source.zip';meta=json.loads((out/'candidate-archive.json').read_text())
 if sha(archive)!=meta['sha256']:raise RuntimeError('source archive digest mismatch')
 with zipfile.ZipFile(archive) as z:
  if z.testzip():raise RuntimeError('source archive corrupted')
 checks=json.loads((out/'experiment-final-checks.json').read_text())
 if any(x.get('exit',0)!=0 for x in checks) or not any(x.get('name')=='patch_byte_match' and x.get('value') for x in checks):raise RuntimeError('experimental archive validation incomplete')
 for f in ['pipocket-C3-local-debug.apk','startup-retry-experimental.patch','startup-retry-engine_service.dart','startup_auto_retry_test.dart','startup_real_retry_test.dart']:
  p=out/f
  if not p.is_file():raise RuntimeError('missing '+f)
  entry[f+'_sha256']=sha(p)
 entry['source_archive_sha256']=meta['sha256']
 shutil.rmtree(target)
 entry['status']='removed' if not target.exists() else 'still-exists'
except Exception:
 entry['status']='failed-retained'
 entry['error']=traceback.format_exc()
(out/'cleanup-owned.json').write_text(json.dumps(entry,indent=2),encoding='utf8')
print(json.dumps(entry,indent=2))
if entry['status']!='removed':raise SystemExit(1)
