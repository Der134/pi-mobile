from pathlib import Path
import hashlib
import json
import subprocess
import zipfile

out = Path(__file__).resolve().parent
project = out.parents[3]
meta = json.loads((out / 'TEMP.json').read_text())
work, repo = Path(meta['root']), Path(meta['repo'])
delivery = out / 'DS1'
rows = json.loads((delivery / 'SETTINGS-PATCH-VERIFICATION.json').read_text())['files']
old_delivery = project / 'docs/pi-1.5-handoff/deepseek-workers/DS1-R2/files'
stage = work / 'ds1-closeout-before'
stage.mkdir()
commands, merges = [], []
with zipfile.ZipFile(project / 'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip') as z:
    for row in rows:
        rel = row['path']
        old = (old_delivery / rel).read_bytes() if (old_delivery / rel).exists() else z.read(rel)
        assert hashlib.sha256(old).hexdigest() == row['beforeSha256']
        p = stage / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(old)
for name in ['product-settings-closeout-on-ds1-r2.patch', 'tests-settings-closeout.patch']:
    patch = delivery / name
    for options in [['--check'], []]:
        argv = ['git', '-c', 'core.autocrlf=false', 'apply', *options, str(patch)]
        r = subprocess.run(argv, cwd=stage, capture_output=True)
        commands.append({'argv': argv, 'cwd': str(stage), 'exit': r.returncode, 'stderr': r.stderr.decode('utf8', errors='replace')})
        assert r.returncode == 0, r.stderr
with zipfile.ZipFile(project / 'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip') as z:
    for row in rows:
        rel = row['path']; current = repo / rel; theirs = stage / rel
        assert hashlib.sha256(theirs.read_bytes()).hexdigest() == row['afterSha256']
        old = (old_delivery / rel).read_bytes() if (old_delivery / rel).exists() else z.read(rel)
        if current.read_bytes() == old:
            current.write_bytes(theirs.read_bytes()); result = 0
        else:
            base = work / 'ds1-closeout-common' / rel
            base.parent.mkdir(parents=True, exist_ok=True); base.write_bytes(old)
            r = subprocess.run(['git', 'merge-file', '--stdout', str(current), str(base), str(theirs)], capture_output=True)
            result = r.returncode
            artifact = out / 'settings-merge-results' / rel
            artifact.parent.mkdir(parents=True, exist_ok=True); artifact.write_bytes(r.stdout)
            if result == 0: current.write_bytes(r.stdout)
        merges.append({'path': rel, 'exit': result, 'method': 'R2 common ancestor + verified closeout after-image + current C4/lens/debug edits'})
assert all(r['exit'] == 0 for r in merges), merges
for p in (stage / 'app/test').rglob('*'):
    if p.is_file():
        target = repo / p.relative_to(stage)
        assert not target.exists()
        target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(p.read_bytes())
(out / 'SETTINGS-CLOSEOUT-MERGE.json').write_text(json.dumps({'commands': commands, 'merges': merges}, indent=2), encoding='utf8')
print(json.dumps({'merged': len(merges), 'conflicts': 0}))
