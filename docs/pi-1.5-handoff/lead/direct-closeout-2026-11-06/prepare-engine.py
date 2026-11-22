from pathlib import Path
import hashlib
import json
import subprocess
import tarfile

out = Path(__file__).resolve().parent
project = out.parents[3]
meta = json.loads((out / 'TEMP.json').read_text())
work, repo = Path(meta['root']), Path(meta['repo'])
engine = work / 'engine'
assert not engine.exists()
engine.mkdir()
source = project / 'docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/pi.tgz'
assert hashlib.sha256(source.read_bytes()).hexdigest() == 'b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801'
members = []
with tarfile.open(source) as t:
    assert all(not Path(m.name).is_absolute() and '..' not in Path(m.name).parts and not m.issym() and not m.islnk() for m in t.getmembers())
    t.extractall(engine, filter='data')
    for m in t.getmembers():
        if m.isfile():
            data = t.extractfile(m).read()
            assert (engine / m.name).read_bytes() == data
            members.append({'path': m.name, 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data), 'mode': m.mode})
patch = project / 'docs/pi-1.5-handoff/deepseek-workers/DS2-R1/patches/route-r1-vs-asset14-pi.patch'
commands = []
for options in [['--check'], []]:
    argv = ['git', '-c', 'core.autocrlf=false', 'apply', *options, str(patch)]
    result = subprocess.run(argv, cwd=engine, capture_output=True)
    commands.append({'argv': argv, 'exit': result.returncode, 'stderr': result.stderr.decode('utf8', errors='replace')})
    assert result.returncode == 0, result.stderr
(out / 'ENGINE-INPUT-MEMBERS.json').write_text(json.dumps(members, indent=2), encoding='utf8')
(out / 'ENGINE-PREPARATION.json').write_text(json.dumps({'engine': str(engine), 'sourceSha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'files': len(members), 'commands': commands, 'status': 'Actual schema14 runtime extracted and package-manager lens route applied; final repack pending additional verified fixes'}, indent=2), encoding='utf8')
for relative in ['dist/extensions/mcp/config.js', 'dist/core/auth-storage.js']:
    p = engine / 'pi-apk' / relative
    target = out / 'reference' / Path(relative).name
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(p.read_bytes())
print(json.dumps({'engine': str(engine), 'files': len(members), 'routeCheckApply': True}))
