from pathlib import Path
import copy
import gzip
import hashlib
import io
import json
import tarfile
import zipfile

out = Path(__file__).resolve().parent
project = out.parents[3]
meta = json.loads((out / 'TEMP.json').read_text())
repo, work = Path(meta['repo']), Path(meta['root'])
engine = work / 'engine'
source = project / 'docs/pi-1.5-handoff/lead/schema-nine-fix/candidate/app/assets/engine/pi.tgz'
bundle = out / 'BUNDLE-V2/bundle-runtime-v2.zip'
assert hashlib.sha256(source.read_bytes()).hexdigest() == 'b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801'
assert hashlib.sha256(bundle.read_bytes()).hexdigest() == '01df756020d5954e67077f0005b0a918f56db36f689ca28cada00735041491c2'
delivery = json.loads((out / 'BUNDLE-V2/BUNDLE-DELIVERY.json').read_text())
new_files = delivery['afterBundleFiles']
with zipfile.ZipFile(bundle) as z:
    assert z.testzip() is None and set(z.namelist()) == set(new_files)
    bundle_content = {}
    for name in z.namelist():
        assert name.startswith('dist/bundle/') and '..' not in Path(name).parts
        data = z.read(name)
        assert hashlib.sha256(data).hexdigest() == new_files[name]
        bundle_content['pi-apk/' + name] = data
        p = engine / 'pi-apk' / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)

allowed = {'pi-apk/dist/core/package-manager.js', 'pi-apk/dist/core/settings-manager.js', 'pi-apk/dist/core/auth-storage.js', 'pi-apk/dist/extensions/mcp/config.js'}
before_files, after_files = {}, {}
changed, removed = [], []
provenance = {'classification': 'PiPocket local patch, not an unmodified upstream npm package', 'upstreamVersion': '1.5.0', 'upstreamCommit': 'f9a26365568127461c47a07a37dcb42c140a3ac5', 'schema14InputArchiveSha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'assetVersion': 16, 'changes': ['schema nine counterexamples retained and now rebuilt into actual CLI', 'managed Android selected-package route with independent lens priority and protected user choices', 'MCP same-file shared lock', 'settings and auth first-create shared lock'], 'bundle': {'archiveSha256': hashlib.sha256(bundle.read_bytes()).hexdigest(), 'files': len(new_files), 'buildEvidence': 'BUNDLE-V2/BUILD.json and BUILD-METAFILES.json', 'actualCLIEvidence': 'BUNDLE-V2/CLI-green.json and SCHEMA-MAIN-CLI.json'}, 'modifiedModules': {p: hashlib.sha256((engine / p).read_bytes()).hexdigest() for p in sorted(allowed)}}
provenance_name = 'pi-apk/pipocket-local-modifications.json'
provenance_bytes = (json.dumps(provenance, indent=2) + '\n').encode('utf8')
final_target = repo / 'app/assets/engine/pi.tgz'
target = work / 'repack-v2/pi.tgz'
target.parent.mkdir(exist_ok=True)
with tarfile.open(source) as old, target.open('wb') as raw:
    old_bundle_metadata = {m.name: m for m in old.getmembers() if m.isfile() and m.name.startswith('pi-apk/dist/bundle/')}
    with gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0) as compressed, tarfile.open(fileobj=compressed, mode='w|') as new:
        for member in old.getmembers():
            old_data = old.extractfile(member).read() if member.isfile() else None
            if old_data is not None:
                before_files[member.name] = {'sha256': hashlib.sha256(old_data).hexdigest(), 'bytes': len(old_data), 'mode': member.mode}
            if member.name.startswith('pi-apk/dist/bundle/'):
                if member.isfile() and member.name not in bundle_content: removed.append(member.name)
                continue
            data = old_data
            if member.isfile():
                data = (out / 'BUNDLE-V2/input-modules' / member.name.removeprefix('pi-apk/')).read_bytes() if member.name in allowed else old_data
                if data != old_data:
                    assert member.name in allowed, member.name
                    changed.append(member.name)
            current = copy.copy(member)
            if data is not None: current.size = len(data)
            new.addfile(current, io.BytesIO(data) if data is not None else None)
        for name, data in sorted(bundle_content.items()):
            info = copy.copy(old_bundle_metadata[name]) if name in old_bundle_metadata else tarfile.TarInfo(name)
            info.size = len(data); info.mode = old_bundle_metadata[name].mode if name in old_bundle_metadata else 0o644
            new.addfile(info, io.BytesIO(data))
        info = tarfile.TarInfo(provenance_name); info.size = len(provenance_bytes); info.mode = 0o644
        new.addfile(info, io.BytesIO(provenance_bytes))
assert set(changed) == allowed
with tarfile.open(target) as t:
    for member in t.getmembers():
        if member.isfile():
            data = t.extractfile(member).read()
            after_files[member.name] = {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data), 'mode': member.mode}
            if not member.name.startswith('pi-apk/dist/bundle/') and member.name not in allowed and member.name != provenance_name:
                assert after_files[member.name] == before_files[member.name], member.name
assert {name for name in after_files if name.startswith('pi-apk/dist/bundle/')} == set(bundle_content)
expected = {name for name in before_files if not name.startswith('pi-apk/dist/bundle/')} | set(bundle_content) | {provenance_name}
assert set(after_files) == expected
assert {p.removeprefix('pi-apk/'):after_files[p]['sha256'] for p in allowed} == delivery['overlayModules']
final_target.write_bytes(target.read_bytes())
assert hashlib.sha256(final_target.read_bytes()).hexdigest() == hashlib.sha256(target.read_bytes()).hexdigest()
target = final_target
manifest = repo / 'app/assets/engine/engine_manifest.json'
manifest.write_bytes(b'{"assetVersion": 16, "piVersion": "1.5.0"}\n')
(out / 'PI-V2-FINAL-MEMBERS.json').write_text(json.dumps(after_files, indent=2), encoding='utf8')
(out / 'LOCAL-PI-V2-PROVENANCE.json').write_bytes(provenance_bytes)
report = {'path': str(target), 'sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'bytes': target.stat().st_size, 'manifestSha256': hashlib.sha256(manifest.read_bytes()).hexdigest(), 'assetVersion': 16, 'piVersion': '1.5.0', 'originalFiles': len(before_files), 'finalFiles': len(after_files), 'modifiedUnbundledModules': changed, 'bundleFinalFiles': len(bundle_content), 'obsoleteBundleFilesOmittedFromArchive': removed, 'allOtherOriginalMemberBytesAndModesUnchanged': True, 'finalEngineExtraction': 'pending; final archive itself completely verified'}
(out / 'PI-V2-REPACK.json').write_text(json.dumps(report, indent=2), encoding='utf8')
print(json.dumps({k: v for k, v in report.items() if k != 'obsoleteBundleFilesOmittedFromArchive'}))
