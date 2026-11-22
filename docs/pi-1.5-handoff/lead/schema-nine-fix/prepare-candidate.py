from pathlib import Path
import difflib, hashlib, json, shutil, tarfile, zipfile

out = Path(__file__).resolve().parent
project = out.parents[3]
work = Path(json.loads((out/'work-root.json').read_text(encoding='utf8'))['root'])
source = work/'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5'
pkg = source/'packages/schema'
runtime = work/'engine-final/pi-apk'
if not runtime.exists():
    with tarfile.open(project/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz') as archive:
        assert all(not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and (m.isfile() or m.isdir()) for m in archive)
        archive.extractall(work/'engine-final',filter='data')
target = runtime/'node_modules/@earendil-works/pi-schema'
sha = lambda b: hashlib.sha256(b).hexdigest()
save = lambda name, obj: (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')

original = {}
with tarfile.open(project/'docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz') as archive:
    for item in archive:
        key = item.name.split('/',1)[-1]
        if key.startswith('packages/schema/') and item.isfile():
            original[key] = archive.extractfile(item).read()
changes, patch = [], []
for path in sorted(pkg.rglob('*')):
    if not path.is_file() or 'dist' in path.relative_to(pkg).parts or 'node_modules' in path.relative_to(pkg).parts: continue
    key = path.relative_to(source).as_posix()
    after = path.read_bytes()
    if original.get(key) == after: continue
    before = original.get(key,b'')
    changes.append({'path':key,'before':sha(before) if key in original else None,'after':sha(after),'bytes':len(after)})
    patch.extend(difflib.unified_diff(before.decode('utf8').splitlines(True),after.decode('utf8').splitlines(True),fromfile='a/'+key if key in original else '/dev/null',tofile='b/'+key))
assert changes and all('/src/' in x['path'] or '/test/' in x['path'] or x['path'].endswith('/README.md') for x in changes)
patch_bytes = ''.join(patch).encode('utf8')
(out/'schema-nine.patch').write_bytes(patch_bytes)
save('source-changes.json',changes)
check = work/'patch-check'
for name, data in original.items():
    p = check/name
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(data)
with zipfile.ZipFile(out/'source-overlay.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for record in changes: archive.write(source/record['path'],record['path'])
with zipfile.ZipFile(out/'schema-dist.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for path in sorted((pkg/'dist').rglob('*')):
        if path.is_file(): archive.write(path,path.relative_to(pkg).as_posix())

before = {p.relative_to(target).as_posix():sha(p.read_bytes()) for p in target.rglob('*') if p.is_file()}
assert set(p.relative_to(target/'dist').as_posix() for p in (target/'dist').rglob('*') if p.is_file()) <= set(p.relative_to(pkg/'dist').as_posix() for p in (pkg/'dist').rglob('*.js'))
for path in (pkg/'dist').rglob('*.js'):
    destination=target/'dist'/path.relative_to(pkg/'dist')
    destination.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(path,destination)
shutil.copyfile(pkg/'README.md',target/'README.md')
provenance = {
    'id':'pipocket-schema-nine-20261105', 'classification':'local patch; not an unmodified upstream npm package',
    'upstreamVersion':'1.5.0','upstreamCommit':'f9a26365568127461c47a07a37dcb42c140a3ac5',
    'upstreamAssetSha256':'65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c',
    'patchSha256':sha(patch_bytes),'sourceChanges':changes,
    'builtDist':{p.relative_to(pkg).as_posix():sha(p.read_bytes()) for p in sorted((pkg/'dist').rglob('*')) if p.is_file()},
    'runtimeJs':{p.relative_to(pkg).as_posix():sha(p.read_bytes()) for p in sorted((pkg/'dist').rglob('*.js'))},
    'newThirdPartyDependencies':0,
}
(target/'pipocket-patch.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf8')
after = {p.relative_to(target).as_posix():sha(p.read_bytes()) for p in target.rglob('*') if p.is_file()}
save('runtime-package-changes.json',{'before':before,'after':after,'changed':[name for name in after if before.get(name)!=after[name]],'removed':list(set(before)-set(after))})
save('provenance.json',provenance)
manifest = out/'candidate/app/assets/engine/engine_manifest.json'
manifest.parent.mkdir(parents=True,exist_ok=True)
manifest.write_text('{"assetVersion": 14, "piVersion": "1.5.0"}\n',encoding='utf8')
(out/'W3-to-schema.patch').write_text('--- a/app/assets/engine/engine_manifest.json\n+++ b/app/assets/engine/engine_manifest.json\n@@ -1 +1 @@\n-{"assetVersion": 13, "piVersion": "1.5.0"}\n+{"assetVersion": 14, "piVersion": "1.5.0"}\n',encoding='utf8')
print(json.dumps({'changedSourceFiles':len(changes),'patchSha256':sha(patch_bytes),'runtimeDistFiles':len(provenance['builtDist'])}))
