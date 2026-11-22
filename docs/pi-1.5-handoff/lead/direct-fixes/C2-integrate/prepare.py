from pathlib import Path
import hashlib,json,tempfile,tarfile,zipfile

out=Path(__file__).resolve().parent
root=out.parents[4]
archive=root/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
work=Path(tempfile.mkdtemp(prefix='pipocket-c2-deploy-'))
(out/'work-root.json').write_text(json.dumps({'root':str(work)},indent=2),encoding='utf8')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and Path(n).name.lower() not in ['auth.json','key.properties'] and not n.endswith('.keystore') for n in z.namelist())
    z.extractall(work/'repo')
asset=root/'docs/pi-1.5-handoff/C2-R5/lens-assets-candidate.tgz'
assert hashlib.sha256(asset.read_bytes()).hexdigest()=='6563b91213bb4135591b174bc9df322b8f6bd6487da1c7adbbf57247bf97f0ed'
with tarfile.open(asset) as t:t.extractall(work/'lens',filter='data')
with tarfile.open(root/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz') as t:t.extractall(work/'engine',filter='data')
print(str(work))
