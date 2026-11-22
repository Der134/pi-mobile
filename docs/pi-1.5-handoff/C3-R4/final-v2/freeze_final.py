import json,pathlib,hashlib,zipfile,difflib
out=pathlib.Path('docs/pi-1.5-handoff/C3-R4/final-v2').resolve(); root=pathlib.Path((out.parent/'temp-path.txt').read_text().strip()); repo=root/'repo-fix'; rows=json.loads((out.parent/'final-v2-checks/source-before.json').read_text()); original=zipfile.ZipFile(out.parent.parent/'C3-R3/final-ui/candidate-source.zip')
def hashfile(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
for r in rows:
 p=repo.joinpath(*pathlib.PurePosixPath(r['path']).parts)
 if hashfile(p)!=r['sha256'] or p.stat().st_size!=r['bytes']:raise RuntimeError('source drift '+r['path'])
product=['app/lib/chat_page.dart','app/lib/chat_reducer.dart','app/lib/session_manager.dart']; tests=['app/test/logic/compact_stop_test.dart','app/test/runtime/c3_abort_wiring_test.dart']
for label,files in [('product',product),('tests',tests)]:
 patch=[]
 for name in files:
  try: before=original.read(name).decode('utf8').splitlines(keepends=True)
  except KeyError: before=[]
  after=(repo/name).read_text(encoding='utf8').splitlines(keepends=True)
  patch.extend(difflib.unified_diff(before,after,fromfile=('a/'+name if before else '/dev/null'),tofile='b/'+name))
 (out/(label+'.patch')).write_text(''.join(patch),encoding='utf8',newline='')
archive=out/'candidate-source.zip'
if archive.exists():raise RuntimeError('archive exists')
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for r in rows:z.write(repo/r['path'],r['path'])
with zipfile.ZipFile(archive) as z:
 if z.testzip() is not None:raise RuntimeError('invalid archive')
 if len(z.namelist())!=len(rows):raise RuntimeError('entry count')
 for r in rows:
  if hashlib.sha256(z.read(r['path'])).hexdigest()!=r['sha256']:raise RuntimeError('mismatch '+r['path'])
(out/'frozen.json').write_text(json.dumps({'archive':str(archive),'sha256':hashfile(archive),'count':len(rows),'manifest':'../final-v2-checks/source-before.json','product_patch':hashfile(out/'product.patch'),'tests_patch':hashfile(out/'tests.patch')},indent=2),encoding='utf8')
print((out/'frozen.json').read_text())
