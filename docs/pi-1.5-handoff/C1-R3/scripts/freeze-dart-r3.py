from run import *
from urllib.parse import urlparse,unquote
from concurrent.futures import ThreadPoolExecutor
config=ROOT/'baseline/app/.dart_tool/package_config.json';j=json.loads(config.read_text());paths=set();packages=[]
for p in j['packages']:
 uri=p['rootUri']
 base=Path(unquote(urlparse(uri).path).lstrip('/')) if uri.startswith('file:') else (config.parent/uri).resolve()
 lib=(base/p.get('packageUri','lib/')).resolve()
 if p['name']=='pipocket':continue
 files=[x for x in lib.rglob('*') if x.is_file()] if lib.is_dir() else []
 for name in ['pubspec.yaml','LICENSE']:
  q=base/name
  if q.is_file():files.append(q)
 for x in files:assert x.name.lower()!='auth.json'
 paths.update(files);packages.append({'name':p['name'],'root':str(base),'packageUri':str(lib),'fileCount':len(files),'languageVersion':p.get('languageVersion')})
for path in [shutil.which('node'),'F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','F:/flutter-sdk/bin/cache/dart-sdk/bin/snapshots/analysis_server_aot.dart.snapshot','F:/flutter-sdk/bin/cache/dart-sdk/bin/snapshots/dartdev_aot.dart.snapshot']:
 p=Path(path)
 if p.is_file():paths.add(p)
def row(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':digest(p)}
with ThreadPoolExecutor(max_workers=8) as pool:records=list(pool.map(row,sorted(paths)))
save('FINAL-DART-DEPENDENCIES.json',{'packages':packages,'files':records,'scope':'actual package_config resolved packageUri source plus metadata and executable snapshots; no Android APK built'})
print('Dart package sources',len(packages),len(records))
