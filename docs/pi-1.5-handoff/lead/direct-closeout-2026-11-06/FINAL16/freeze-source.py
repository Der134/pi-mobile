from pathlib import Path
import hashlib
import json
import zipfile

out = Path(__file__).resolve().parent
root = out.parent
repo = Path(json.loads((root / 'TEMP.json').read_text())['repo'])
rows = json.loads((out / 'SOURCE-BEFORE-BUILD.json').read_text())
archive = out / 'candidate-source.zip'
with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for row in rows:
        name = row['path']
        assert '..' not in Path(name).parts and not Path(name).is_absolute()
        data = (repo / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == row['sha256'], name
        entry = zipfile.ZipInfo(name, (2026, 11, 6, 0, 0, 0))
        entry.compress_type = zipfile.ZIP_DEFLATED
        entry.external_attr = 0o100644 << 16
        z.writestr(entry, data)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.infolist()) == len(rows)
    for row in rows:
        assert hashlib.sha256(z.read(row['path'])).hexdigest() == row['sha256']
record = {'path': archive.name, 'sha256': hashlib.sha256(archive.read_bytes()).hexdigest(), 'bytes': archive.stat().st_size, 'files': len(rows), 'zipTest': True, 'eachMemberMatchesFrozenSource': True, 'assetVersion': 16, 'piVersion': '1.5.0', 'scope': 'Candidate source only, no build identity overlay, no release/signature acceptance; obsolete asset15 invalid remains archived separately'}
(out / 'SOURCE-ARCHIVE.json').write_text(json.dumps(record, indent=2), encoding='utf8')
print(json.dumps(record))
