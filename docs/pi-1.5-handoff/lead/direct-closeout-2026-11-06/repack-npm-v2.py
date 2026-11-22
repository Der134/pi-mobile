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
source_zip = project / 'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert hashlib.sha256(source_zip.read_bytes()).hexdigest() == '9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
with zipfile.ZipFile(source_zip) as z:
    cli_bytes = z.read('app/assets/engine/npm.tgz')
extensions = repo / 'app/assets/engine/npm.tgz'
assert hashlib.sha256(extensions.read_bytes()).hexdigest() == 'cfe1e0828ad0255d4ee5656c9f3ec71b99b34f94299d89f013bc86751310b09d'
stage = work / 'repack-v2'; stage.mkdir(exist_ok=True)
target = stage / 'npm.tgz'
required = {'npm/bin/npm-cli.js', 'npm/lib/cli.js', 'npm/package.json'}
cli_members, extension_members, final_members = {}, {}, {}
def row(member, data):
    return {'sha256': hashlib.sha256(data).hexdigest() if data is not None else None, 'bytes': len(data) if data is not None else 0, 'type': member.type.decode('ascii'), 'linkname': member.linkname, 'mode': member.mode}
with tarfile.open(fileobj=io.BytesIO(cli_bytes)) as cli, tarfile.open(extensions) as ext, target.open('wb') as raw:
    assert required <= set(cli.getnames())
    package = json.load(cli.extractfile('npm/package.json'))
    assert package['name'] == 'npm' and package.get('version')
    extension_package = json.load(ext.extractfile('npm/package.json'))
    assert extension_package['name'] == 'pi-extensions'
    versions = {}
    for name in extension_package['dependencies']:
        package_name = 'npm/node_modules/' + name + '/package.json'
        manifest = json.load(ext.extractfile(package_name))
        assert manifest['name'] == name
        versions[name] = manifest['version']
    with gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0) as compressed, tarfile.open(fileobj=compressed, mode='w|') as new:
        for member in cli.getmembers():
            data = cli.extractfile(member).read() if member.isfile() else None
            cli_members[member.name] = row(member, data)
            new.addfile(copy.copy(member), io.BytesIO(data) if data is not None else None)
        for member in ext.getmembers():
            assert member.name == 'npm' or member.name.startswith('npm/')
            data = ext.extractfile(member).read() if member.isfile() else None
            current = copy.copy(member)
            current.pax_headers = dict(member.pax_headers)
            current.name = 'npm/pipocket-extensions' + member.name[len('npm'):]
            if 'path' in current.pax_headers:
                current.pax_headers['path'] = current.name
            if current.islnk() and current.linkname.startswith('npm/'):
                current.linkname = 'npm/pipocket-extensions' + current.linkname[len('npm'):]
                if 'linkpath' in current.pax_headers:
                    current.pax_headers['linkpath'] = current.linkname
            extension_members[current.name] = row(current, data)
            assert current.name not in cli_members
            new.addfile(current, io.BytesIO(data) if data is not None else None)
        provenance = {'classification': 'Original npm CLI runtime retained; fixed selected extension dependency tree isolated beneath pipocket-extensions', 'npmCliVersion': package['version'], 'npmCliArchiveSha256': hashlib.sha256(cli_bytes).hexdigest(), 'fixedExtensionArchiveSha256': hashlib.sha256(extensions.read_bytes()).hexdigest(), 'bundledPackages': versions, 'rootEnvironment': 'PIPOCKET_BUNDLED_PACKAGES_ROOT=<support>/npm/pipocket-extensions/node_modules', 'automaticEnabling': False, 'localPowerlinePatchSha256': 'ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973'}
        data = (json.dumps(provenance, indent=2) + '\n').encode('utf8')
        extra = tarfile.TarInfo('npm/pipocket-local-modifications.json'); extra.mode = 0o644; extra.size = len(data)
        new.addfile(extra, io.BytesIO(data))
with tarfile.open(target) as t:
    assert required <= set(t.getnames())
    assert json.load(t.extractfile('npm/package.json'))['name'] == 'npm'
    for member in t.getmembers():
        data = t.extractfile(member).read() if member.isfile() else None
        final_members[member.name] = row(member, data)
for name, value in cli_members.items(): assert final_members[name] == value, name
for name, value in extension_members.items(): assert final_members[name] == value, name
assert set(final_members) == set(cli_members) | set(extension_members) | {'npm/pipocket-local-modifications.json'}
destination = repo / 'app/assets/engine/npm.tgz'
destination.write_bytes(target.read_bytes())
report = {'path': str(destination), 'bytes': destination.stat().st_size, 'sha256': hashlib.sha256(destination.read_bytes()).hexdigest(), 'npmCliVersion': package['version'], 'cliRequiredEntriesPresent': True, 'originalCliArchiveSha256': hashlib.sha256(cli_bytes).hexdigest(), 'originalCliMembersUnchanged': len(cli_members), 'nestedExtensionMembers': len(extension_members), 'finalMembers': len(final_members), 'bundledVersions': versions, 'noDependencyClosureOverwrites': True, 'invalid15Predecessor': 'NPM-REPACK.json; replaced, never install its bytes'}
(out / 'NPM-V2-REPACK.json').write_text(json.dumps(report, indent=2), encoding='utf8')
(out / 'NPM-V2-MEMBERS.json').write_text(json.dumps(final_members, indent=2), encoding='utf8')
print(json.dumps(report))
