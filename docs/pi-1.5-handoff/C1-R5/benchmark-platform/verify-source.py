import hashlib, json, pathlib, sys, tarfile

archive, source, output = map(pathlib.Path, sys.argv[1:])
rows = []
with tarfile.open(archive, 'r:gz') as tar:
    for member in tar.getmembers():
        if not member.isfile():
            continue
        relative = pathlib.PurePosixPath(member.name).parts[1:]
        path = source.joinpath(*relative)
        expected = hashlib.sha256(tar.extractfile(member).read()).hexdigest()
        actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        rows.append({'path': '/'.join(relative), 'expected': expected, 'actual': actual, 'matches': expected == actual})
record = {'archiveSha256': hashlib.sha256(archive.read_bytes()).hexdigest(), 'source': str(source), 'files': len(rows), 'allOriginalFilesMatch': all(x['matches'] for x in rows), 'rows': rows}
output.write_text(json.dumps(record, indent=2))
assert record['allOriginalFilesMatch']
print(json.dumps({'files': len(rows), 'allOriginalFilesMatch': True}))
