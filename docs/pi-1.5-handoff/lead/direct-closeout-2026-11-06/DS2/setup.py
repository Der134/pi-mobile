from pathlib import Path
import datetime, hashlib, json, shutil, subprocess, tempfile

out = Path(__file__).resolve().parent
project = out.parents[4]
source = project / 'docs/pi-1.5-handoff/deepseek-workers/DS2-R2'
manifest = source / 'SHA256.json'
rows = json.loads(manifest.read_text(encoding='utf8'))['files']
errors = []
for repeat in range(2):
    for row in rows:
        p = source / row['path']
        assert p.resolve().is_relative_to(source.resolve())
        if hashlib.sha256(p.read_bytes()).hexdigest() != row['sha256'] or p.stat().st_size != row['bytes']:
            errors.append([repeat, row['path']])
assert not errors
work = Path(tempfile.mkdtemp(prefix='pipocket-ds2-direct-20261106-'))
shutil.copytree(source, work / 'candidate')
(work / 'test-temp').mkdir()
for label, repo in [('root', project), ('app', project/'pipocket')]:
    r = subprocess.run(['git','-C',str(repo),'status','--porcelain=v1','-uno'], capture_output=True)
    assert r.returncode == 0
    (out / (label+'-status-before.txt')).write_bytes(r.stdout)
(out / 'TEMP.json').write_text(json.dumps({'root':str(work),'createdAt':datetime.datetime.now().astimezone().isoformat(),'purpose':'DS2 direct closeout only; no device; no old temp reuse'}, indent=2), encoding='utf8')
(out / 'INPUTS.json').write_text(json.dumps({'DS2R2ManifestSha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'members':len(rows),'doubleReadAllMatch':True,'source':str(source)}, indent=2), encoding='utf8')
print(json.dumps({'work':str(work),'members':len(rows),'manifestSha256':hashlib.sha256(manifest.read_bytes()).hexdigest()}))
