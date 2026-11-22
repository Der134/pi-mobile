from pathlib import Path
import copy,gzip,hashlib,io,json,tarfile,zipfile

lead=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
candidate=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/shortcircuit-candidate.js')
apk=lead/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk'
dest=lead/'matrix/candidate-managed-version-v6'
dest.mkdir(exist_ok=False)
with zipfile.ZipFile(apk) as z:
    archive=z.read('assets/flutter_assets/assets/engine/lens-assets.tgz')
    manifest_bytes=z.read('assets/flutter_assets/assets/engine/lens-assets-manifest.json')
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(archive)=='6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7'
assert sha(manifest_bytes)=='7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d'
new=candidate.read_bytes()
assert sha(new)=='c0978a19bba10d279895bc1d3915c8a503a4505bc6fec0225874c45d22a93a9a'
member='package/npm/node_modules/pi-lens/dist/index.js'
out=io.BytesIO(); seen=set(); original={}; changed=[]
with tarfile.open(fileobj=io.BytesIO(archive),mode='r:gz') as src, gzip.GzipFile(fileobj=out,mode='wb',filename='',mtime=0) as gz, tarfile.open(fileobj=gz,mode='w') as dst:
    for item in src:
        assert item.name not in seen and not item.name.startswith('/') and '..' not in Path(item.name).parts
        assert item.isfile() or item.isdir()
        seen.add(item.name)
        body=src.extractfile(item).read() if item.isfile() else None
        if body is not None: original[item.name]=sha(body)
        if item.name==member:
            assert sha(body)=='686c2aa950fabde708be278b8f05a7f66230b12430cc571f6b5a579f804558c9'
            body=new;item=copy.copy(item);item.size=len(body);changed.append(item.name)
        dst.addfile(item,io.BytesIO(body) if body is not None else None)
assert changed==[member]
output=out.getvalue()
with tarfile.open(fileobj=io.BytesIO(output),mode='r:gz') as check:
    after={x.name:sha(check.extractfile(x).read()) for x in check if x.isfile()}
assert set(original)==set(after)
assert [k for k in original if original[k]!=after[k]]==[member]
manifest=json.loads(manifest_bytes)
key='npm/node_modules/pi-lens/dist/index.js'
assert manifest['files'][key]==original[member]
manifest['files'][key]=after[member]
manifest['version']=5
manifest['archiveSha256']=sha(output)
new_manifest=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
(dest/'lens-assets.tgz').write_bytes(output)
(dest/'lens-assets-manifest.json').write_bytes(new_manifest)
record={'status':'diagnostic candidate; not accepted','sourceAPK':sha(apk.read_bytes()),'originalArchive':sha(archive),'originalManifest':sha(manifest_bytes),'candidateArchive':sha(output),'candidateManifest':sha(new_manifest),'candidateIndex':sha(new),'version':5,'members':len(seen),'regularFiles':len(after),'changed':changed,'toolsManifestMembers':sum(k.startswith('tools/') for k in manifest['files'])}
(dest/'PACKAGE-VERIFY.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record,indent=2))
