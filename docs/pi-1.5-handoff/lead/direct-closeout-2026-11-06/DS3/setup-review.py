from pathlib import Path
import datetime, hashlib, json, shutil, subprocess, tempfile

out = Path(__file__).resolve().parent
project = out.parents[4]
source = project / 'docs/pi-1.5-handoff/deepseek-workers/DS3-R2'
manifest = source / 'SHA256.json'
assert hashlib.sha256(manifest.read_bytes()).hexdigest() == '8673964c46e348d71be9a79ffa4bd8bfbe7b60821ed1b8a5be5c2297d9d19fdd'
rows = json.loads(manifest.read_text(encoding='utf8'))['rows']
names = {r['path'] for r in rows}
assert len(rows) == len(names) == 104
assert {p.relative_to(source).as_posix() for p in source.rglob('*') if p.is_file() and p != manifest} == names
for repeat in range(2):
    for r in rows:
        path = source / r['path']
        assert path.resolve().is_relative_to(source.resolve())
        assert path.stat().st_size == r['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest() == r['sha256']
work = Path(tempfile.mkdtemp(prefix='pipocket-ds3-closeout-'))
shutil.copytree(source, work / 'delivery')
(work / 'tests-temp').mkdir()
(out / 'WORK.json').write_text(json.dumps({'root': str(work), 'sourceCopy': str(work / 'delivery'), 'ownedBy': 'r2_session_binding_closeout', 'at': datetime.datetime.now().astimezone().isoformat()}, indent=2), encoding='utf8')
(out / 'INPUTS.json').write_text(json.dumps({'manifestSha256': hashlib.sha256(manifest.read_bytes()).hexdigest(), 'rows': len(rows), 'doubleReadAllMatch': True, 'source': str(source)}, indent=2), encoding='utf8')
for label, repo in [('root', project), ('app', project / 'pipocket')]:
    p = subprocess.run(['git', '-C', str(repo), 'status', '--porcelain=v1', '-uno'], capture_output=True)
    assert p.returncode == 0
    (out / (label + '-status-before.txt')).write_bytes(p.stdout)
print(json.dumps({'inputMembers':len(rows),'work':str(work)}))
