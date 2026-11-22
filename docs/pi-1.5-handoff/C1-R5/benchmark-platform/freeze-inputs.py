import hashlib, json, pathlib, platform, shutil, subprocess, tarfile, psutil

out = pathlib.Path(__file__).resolve().parent
workspace = out.parents[3]
root = pathlib.Path((out / 'TEMP-ROOT.txt').read_text().strip())
source = root / 'pi-f9a26365568127461c47a07a37dcb42c140a3ac5'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
inputs = []
for relative in ['package.json', 'package-lock.json', 'packages/schema/package.json', 'packages/schema/CHANGELOG.md', 'packages/schema/README.md', 'packages/schema/test/suite.ts', 'packages/coding-agent/src/utils/tools-manager.ts', 'packages/coding-agent/src/utils/shell.ts']:
    path = source / relative
    target = out / 'upstream' / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, target)
    inputs.append({'path': relative, 'sha256': sha(path), 'bytes': path.stat().st_size})
for path in sorted((source / 'packages/schema/test/bench').glob('*.ts')):
    relative = path.relative_to(source)
    target = out / 'upstream' / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, target)
    inputs.append({'path': relative.as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size})
for name in ['rerun-arm32.mjs', 'rerun-macos.mjs']:
    path = workspace / 'docs/pi-1.5-handoff/C1-R4/scripts' / name
    target = out / name
    shutil.copyfile(path, target)
    inputs.append({'path': str(path.relative_to(workspace)), 'sha256': sha(path), 'bytes': path.stat().st_size})
for relative in ['docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz', 'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz', 'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/engine_manifest.json']:
    path = workspace / relative
    inputs.append({'path': relative, 'sha256': sha(path), 'bytes': path.stat().st_size})
with tarfile.open(workspace / 'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz', 'r:gz') as archive:
    members = []
    for member in archive.getmembers():
        if member.name.endswith(('/dist/utils/tools-manager.js', '/dist/utils/shell.js', '/package.json')) and (member.name.count('/') < 3 or '/dist/utils/' in member.name):
            data = archive.extractfile(member).read()
            members.append({'path': member.name, 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)})
    (out / 'fixed-pi-members.json').write_text(json.dumps(members, indent=2))
lock = json.loads((source / 'package-lock.json').read_text())
installed = []
for path in sorted((source / 'node_modules').glob('*/package.json')) + sorted((source / 'node_modules').glob('@*/*/package.json')):
    data = json.loads(path.read_text())
    key = path.parent.relative_to(source).as_posix()
    entry = lock['packages'].get(key, {})
    version = lock['packages'][entry['resolved']].get('version') if entry.get('link') else entry.get('version')
    installed.append({'name': data.get('name'), 'version': data.get('version'), 'path': key, 'workspaceLink': bool(entry.get('link')), 'lockedVersion': version, 'versionMatches': data.get('version') == version, 'resolved': entry.get('resolved'), 'integrity': entry.get('integrity'), 'packageJsonSha256': sha(path)})
assert all(x['versionMatches'] for x in installed)
(out / 'dependency-install.json').write_text(json.dumps({'sourceLockSha256': sha(source / 'package-lock.json'), 'installed': installed, 'count': len(installed), 'allVersionsMatchLock': True}, indent=2))
cpu = psutil.cpu_count()
environment = {'system': platform.platform(), 'machine': platform.machine(), 'cpuLogical': cpu, 'cpuPhysical': psutil.cpu_count(logical=False), 'memoryTotalBytes': psutil.virtual_memory().total, 'node': subprocess.check_output(['node', '-p', 'JSON.stringify({version:process.version,platform:process.platform,arch:process.arch,versions:process.versions,cpu:require("node:os").cpus()[0].model})'], text=True).strip(), 'npm': subprocess.check_output(['cmd', '/d', '/c', 'npm.cmd --version'], text=True).strip(), 'python': platform.python_version(), 'dependencyChangesOutsideOwnTemp': False}
(out / 'machine.json').write_text(json.dumps(environment, indent=2))
(out / 'INPUTS.json').write_text(json.dumps(inputs, indent=2))
print(json.dumps({'inputs': len(inputs), 'installed': len(installed), 'lockMatches': True}))
