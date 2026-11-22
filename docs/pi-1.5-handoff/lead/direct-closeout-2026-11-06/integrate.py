from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import zipfile

out = Path(__file__).resolve().parent
project = out.parents[3]
meta = json.loads((out / 'TEMP.json').read_text())
work, repo = Path(meta['root']), Path(meta['repo'])
source = project / 'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
workers = project / 'docs/pi-1.5-handoff/deepseek-workers'
log = []
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def apply(patch, cwd):
    for opts in [['--check'], []]:
        argv = ['git', '-c', 'core.autocrlf=false', 'apply', *opts, str(patch)]
        r = subprocess.run(argv, cwd=cwd, capture_output=True)
        log.append({'argv': argv, 'cwd': str(cwd), 'exit': r.returncode, 'stderr': r.stderr.decode('utf8', errors='replace'), 'patchSha256': sha(patch)})
        (out / 'INTEGRATION-STEPS.json').write_text(json.dumps(log, indent=2), encoding='utf8')
        assert r.returncode == 0, r.stderr

assert not (out / 'INTEGRATION-STEPS.json').exists(), 'Do not blindly replay mutations'
for rel in ['C4-R2/hint-fix/aggregate-product.patch', 'C4-R2/hint-fix/aggregate-tests.patch']:
    apply(project / 'docs/pi-1.5-handoff' / rel, repo)
for name in ['product-app-settings-lock-R1-R2-cumulative.patch', 'tests-settings-lock-R1-R2-cumulative.patch']:
    apply(workers / 'DS1-R2/patches' / name, repo)

ds2base = work / 'ds2-fixed'
ds2base.mkdir()
patches = [workers / 'DS2-R1/patches/product-r1-vs-c3r4.patch', workers / 'DS2-R1/patches/tests-r1-vs-c3r4.patch']
paths = set()
with zipfile.ZipFile(source) as z:
    for patch in patches:
        for rel in re.findall(r'^\+\+\+ b/(.+)$', patch.read_text(encoding='utf8'), re.M):
            rel = rel.strip(); paths.add(rel)
            if rel in z.namelist():
                p = ds2base / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(z.read(rel))
for patch in patches:
    apply(patch, ds2base)
apply(project / 'docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/small-fixes/DS2-R1-small.patch', ds2base)

merges = []
with zipfile.ZipFile(source) as z:
    for rel in sorted(paths):
        current = repo / rel
        theirs = ds2base / rel
        old = z.read(rel) if rel in z.namelist() else None
        if not current.exists() or current.read_bytes() == old:
            current.parent.mkdir(parents=True, exist_ok=True)
            current.write_bytes(theirs.read_bytes())
            merges.append({'path': rel, 'method': 'only DS2 changed from verified C3'})
        elif current.read_bytes() == theirs.read_bytes():
            merges.append({'path': rel, 'method': 'same bytes'})
        else:
            assert old is not None, rel
            base = work / 'merge-base' / rel
            base.parent.mkdir(parents=True, exist_ok=True); base.write_bytes(old)
            r = subprocess.run(['git', 'merge-file', '--stdout', str(current), str(base), str(theirs)], capture_output=True)
            target = out / 'merge-results' / rel
            target.parent.mkdir(parents=True, exist_ok=True); target.write_bytes(r.stdout)
            merges.append({'path': rel, 'method': '3-way common C3', 'exit': r.returncode, 'artifact': str(target), 'stderr': r.stderr.decode('utf8', errors='replace')})
            if r.returncode == 0:
                current.write_bytes(r.stdout)

(out / 'THREE-WAY-MERGES.json').write_text(json.dumps(merges, indent=2), encoding='utf8')
conflicts = [r['path'] for r in merges if r.get('exit', 0) != 0]
assert not conflicts, conflicts
apply(workers / 'DS2-R2/patches/tests-dart-public-reset-vs-r1.patch', repo)

# Only fixed overlay assets are copied; code came from checked DS2 patches above.
overlay = project / 'docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/C2-INCOMPLETE-OVERLAY.zip'
assert sha(overlay) == '0b77e0e403257d46e31c5be4b9c99057e0b790a3616a2224524bfc598cfc5301'
overlay_meta = json.loads((overlay.with_suffix('.json')).read_text(encoding='utf8'))
asset_rows = [r for r in overlay_meta['files'] if '/assets/' in r['path'] or '/jniLibs/' in r['path']]
with zipfile.ZipFile(overlay) as z:
    assert z.testzip() is None
    for row in asset_rows:
        data = z.read(row['path']); assert hashlib.sha256(data).hexdigest() == row['sha256']
        p = repo / row['path']; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
for src, target in [(project / 'docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/LENS-STACK-TEST.dart', repo / 'app/test/runtime/leader_lens_stack_test.dart')]:
    shutil.copyfile(src, target)
(out / 'MERGED-BASE.json').write_text(json.dumps({'repo': str(repo), 'overlayAssets': asset_rows, 'stage': 'C3 + C4 accepted components + DS1-R2 + DS2-R1 + leader stack fix + DS2-R2 public test; schema route repack pending'}, indent=2), encoding='utf8')
print(json.dumps({'repo': str(repo), 'patchSteps': len(log), 'threeWay': len(merges), 'conflicts': conflicts}))
