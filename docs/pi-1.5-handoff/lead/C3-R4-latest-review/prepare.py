from pathlib import Path
import hashlib,json,tempfile,zipfile

out=Path(__file__).resolve().parent
root=out.parents[3]
archive=root/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
work=Path(tempfile.mkdtemp(prefix='pipocket-c3-large-lead-'))
(out/'work-root.json').write_text(json.dumps({'root':str(work)},indent=2),encoding='utf8')
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names=z.namelist()
    assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in names)
    assert not any(Path(n).name.lower() in ['auth.json','key.properties'] or n.lower().endswith('.keystore') for n in names)
    z.extractall(work/'repo')
print(str(work))
