import hashlib,json,pathlib,tarfile
base=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
out=base/'heartbeat-diagnostic';v2=base/'matrix/candidate-managed-version-v2'
original=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/artifacts/lens-assets.tgz')
expected={'before':'6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7','archive':'144f66120d46e31f2c53b6c6a536cd8cdc0158fe228f5f5b91a33b02d004bf4c','manifest':'9729415fe1e09d3700e49a79b149bc6d52a88c9b80c31fc758dd521db9316c72','index':'db632b862f67b80b6964c9bf10d77399289929346eeba3b35a03307fd6edd1fb'}
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(original.read_bytes())==expected['before']
archive=v2/'lens-assets.tgz';manifest=v2/'lens-assets-manifest.json'
assert sha(archive.read_bytes())==expected['archive'];assert sha(manifest.read_bytes())==expected['manifest']
def members(p):
    d={}
    with tarfile.open(p,'r:gz') as t:
        for m in t:
            name=pathlib.PurePosixPath(m.name)
            assert m.isfile() and not m.issym() and not m.islnk() and not name.is_absolute() and '..' not in name.parts and m.name.startswith('package/')
            key=m.name[len('package/'):];assert key not in d;d[key]=sha(t.extractfile(m).read())
    return d
before=members(original);after=members(archive);m=json.loads(manifest.read_text(encoding='utf8'))
assert m['version']==5 and m['archiveSha256']==expected['archive'] and m['files']==after
assert len(before)==len(after)==1691 and set(before)==set(after)
changes=[k for k in before if before[k]!=after[k]]
assert changes==['npm/node_modules/pi-lens/dist/index.js']
assert after[changes[0]]==expected['index']
report={'inputs':expected,'version':m['version'],'members':len(after),'changed':changes,
        'nativeSha256':m['nativeSha256'],'archivePath':str(archive),'manifestPath':str(manifest)}
(out/'V2-REVIEW-VERIFY.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps(report))
