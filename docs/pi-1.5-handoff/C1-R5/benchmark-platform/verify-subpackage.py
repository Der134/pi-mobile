import hashlib, json, pathlib, sys

out = pathlib.Path(__file__).resolve().parent
phase = sys.argv[1]
excluded = {'SHA256.json', 'ARCHIVE-VERIFY.json', 'PRE-CLEANUP-VERIFY.json'}
rows = []
for path in sorted(out.rglob('*')):
    if path.is_file() and path.name not in excluded:
        data = path.read_bytes()
        rows.append({'path': path.relative_to(out).as_posix(), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()})
for row in rows:
    data = (out / row['path']).read_bytes()
    assert len(data) == row['bytes'] and hashlib.sha256(data).hexdigest() == row['sha256']
record = {'phase': phase, 'files': len(rows), 'allSizeAndSha256MatchOnSecondRead': True, 'rows': rows}
if phase == 'before-cleanup':
    (out / 'PRE-CLEANUP-VERIFY.json').write_text(json.dumps(record, indent=2))
else:
    (out / 'SHA256.json').write_text(json.dumps(rows, indent=2))
    (out / 'ARCHIVE-VERIFY.json').write_text(json.dumps({'files': len(rows), 'allSizeAndSha256MatchOnSecondRead': True}, indent=2))
print(json.dumps({'phase': phase, 'verifiedFiles': len(rows)}))
