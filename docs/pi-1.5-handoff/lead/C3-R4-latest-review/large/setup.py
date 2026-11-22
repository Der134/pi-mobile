from pathlib import Path
import hashlib,json,tarfile,tempfile

out=Path(__file__).resolve().parent
root=out.parents[4]
work=Path(tempfile.mkdtemp(prefix='pipocket-c3-large-rootcause-'))
(out/'work-root.json').write_text(json.dumps({'root':str(work)},indent=2),encoding='utf8')
asset=root/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz'
assert hashlib.sha256(asset.read_bytes()).hexdigest()=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
with tarfile.open(asset) as archive:
    assert all(not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and (m.isfile() or m.isdir()) for m in archive)
    archive.extractall(work/'engine',filter='data')
print(str(work),flush=True)
