from pathlib import Path
import hashlib
import json
import shutil
import subprocess

out = Path(__file__).resolve().parent
meta = json.loads((out / 'TEMP.json').read_text())
engine = Path(meta['engine'])
assert engine.parent.name.startswith('pipocket-bundle-closeout-20261106-')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
root_engine = Path(meta['sourceEngine'])
overlays = {
    'dist/core/package-manager.js': root_engine / 'dist/core/package-manager.js',
    'dist/extensions/mcp/config.js': root_engine / 'dist/extensions/mcp/config.js',
    'dist/core/settings-manager.js': out.parent / 'DS1/engine-files/pi-apk/dist/core/settings-manager.js',
    'dist/core/auth-storage.js': out.parent / 'DS1/engine-files/pi-apk/dist/core/auth-storage.js',
}
required = {
    'dist/core/settings-manager.js': 'a9ea96ba987c10a3e78e8c5f664f22609e353188371e8072673cd503e7720e21',
    'dist/core/auth-storage.js': '09c4d43f34175c8fec443bc1be81840d74b48dff165c63924d1d7e3ac948e0f7',
}
changes = []
for relative, source in overlays.items():
    before = sha(engine / relative)
    after = sha(source)
    if relative in required:
        assert after == required[relative], relative
    shutil.copyfile(source, engine / relative)
    assert sha(engine / relative) == after
    changes.append({'path': relative, 'source': str(source), 'beforeSha256': before, 'afterSha256': after})
cmd = ['D:/Programs/nodejs/node.exe', str(out / 'build-current-runtime-bundle.mjs'), str(engine), 'F:/Pi/node_modules/esbuild']
p = subprocess.run(cmd, capture_output=True, timeout=120)
(out / 'build.stdout').write_bytes(p.stdout)
(out / 'build.stderr').write_bytes(p.stderr)
metafiles = json.loads((out / 'BUILD-METAFILES.json').read_text()) if p.returncode == 0 else []
inputs = {name for m in metafiles for name in m['inputs']}
assert p.returncode != 0 or all(name in inputs for name in overlays), inputs & overlays.keys()
manifest = {
    'command': cmd, 'exit': p.returncode, 'overlayModules': changes,
    'esbuildVersion': json.loads(Path('F:/Pi/node_modules/esbuild/package.json').read_text())['version'],
    'esbuildPackageSha256': sha(Path('F:/Pi/node_modules/esbuild/package.json')),
    'buildScriptSha256': sha(out / 'build-current-runtime-bundle.mjs'),
    'metafileSha256': sha(out / 'BUILD-METAFILES.json') if metafiles else None,
    'effectiveInputs': {name: sha(engine / name) for name in sorted(inputs) if (engine / name).is_file()},
    'schemaInputs': sorted(name for name in inputs if '/pi-schema/' in name),
}
(out / 'BUILD.json').write_text(json.dumps(manifest, indent=2), encoding='utf8')
print(json.dumps({'exit': p.returncode, 'inputs':len(inputs), 'schemaInputs':len(manifest['schemaInputs']), 'stdout':p.stdout.decode(errors='replace'), 'stderr':p.stderr.decode(errors='replace')[:1200]}))
assert p.returncode == 0
