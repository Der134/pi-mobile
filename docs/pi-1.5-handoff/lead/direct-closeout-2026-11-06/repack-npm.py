from pathlib import Path
import copy
import gzip
import hashlib
import io
import json
import subprocess
import tarfile

out = Path(__file__).resolve().parent
project = out.parents[3]
meta = json.loads((out / 'TEMP.json').read_text())
repo, work = Path(meta['repo']), Path(meta['root'])
source = project / 'docs/pi-1.5-handoff/C3/fixed-npm.tgz'
assert hashlib.sha256(source.read_bytes()).hexdigest() == '44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5'
stage = work / 'powerline-repack'; stage.mkdir()
relative = 'npm/node_modules/pi-powerline-footer/index.ts'
with tarfile.open(source) as t:
    data = t.extractfile(relative).read()
assert hashlib.sha256(data).hexdigest() == '17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd'
index = stage / relative; index.parent.mkdir(parents=True); index.write_bytes(data)
commands = []
def apply(patch, cwd):
    for option in [['--check'], []]:
        argv = ['git', '-c', 'core.autocrlf=false', 'apply', *option, str(patch)]
        result = subprocess.run(argv, cwd=cwd, capture_output=True)
        commands.append({'argv': argv, 'cwd': str(cwd), 'exit': result.returncode, 'stderr': result.stderr.decode('utf8', errors='replace'), 'patchSha256': hashlib.sha256(patch.read_bytes()).hexdigest()})
        assert result.returncode == 0, result.stderr
apply(project / 'docs/pi-1.5-handoff/deepseek-workers/DS4/patches/powerline-rpc.patch', stage)
assert hashlib.sha256(index.read_bytes()).hexdigest() == '006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51'
common_stage = stage / 'common'
common_index = common_stage / 'packages/pi-powerline-footer/index.ts'
common_index.parent.mkdir(parents=True); common_index.write_bytes(index.read_bytes())
apply(project / 'docs/pi-1.5-handoff/deepseek-workers/DS1-R1/patches/product-powerline-common-writer.patch', common_stage)
replacement = common_index.read_bytes()
assert hashlib.sha256(replacement).hexdigest() == 'ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973'
provenance = {'classification': 'local modified runtime; npm lock integrity describes original input archives only', 'upstreamPiVersion': '1.5.0', 'baseArchiveSha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'modifications': [{'path': relative, 'originalSha256': hashlib.sha256(data).hexdigest(), 'afterSha256': hashlib.sha256(replacement).hexdigest(), 'features': ['powerline RPC widgets and dialogs', 'same settings proper-lockfile writer']}], 'upstreamPackageVersionUnchanged': 'pi-powerline-footer@0.22.0'}
provenance_name = 'npm/pipocket-local-modifications.json'
provenance_bytes = (json.dumps(provenance, indent=2) + '\n').encode('utf8')
target = repo / 'app/assets/engine/npm.tgz'
before_members = {}
with tarfile.open(source) as old, target.open('wb') as raw:
    with gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0) as zipped, tarfile.open(fileobj=zipped, mode='w|') as new:
        for member in old.getmembers():
            content = old.extractfile(member).read() if member.isfile() else None
            before_members[member.name] = {'sha256': hashlib.sha256(content).hexdigest() if content is not None else None, 'type': member.type.decode('ascii'), 'linkname': member.linkname, 'mode': member.mode}
            current = copy.copy(member)
            if member.name == relative:
                content = replacement; current.size = len(content)
            new.addfile(current, io.BytesIO(content) if content is not None else None)
        extra = tarfile.TarInfo(provenance_name); extra.size = len(provenance_bytes); extra.mode = 0o644
        new.addfile(extra, io.BytesIO(provenance_bytes))
after_members = {}
with tarfile.open(target) as t:
    for member in t.getmembers():
        content = t.extractfile(member).read() if member.isfile() else None
        after_members[member.name] = {'sha256': hashlib.sha256(content).hexdigest() if content is not None else None, 'type': member.type.decode('ascii'), 'linkname': member.linkname, 'mode': member.mode}
assert set(after_members) - set(before_members) == {provenance_name}
assert set(before_members) - set(after_members) == set()
changed = [name for name in before_members if before_members[name] != after_members[name]]
assert changed == [relative], changed
report = {'path': str(target), 'sha256': hashlib.sha256(target.read_bytes()).hexdigest(), 'bytes': target.stat().st_size, 'originalMembers': len(before_members), 'finalMembers': len(after_members), 'changedMembers': changed, 'addedMembers': [provenance_name], 'otherMembersAndMetadataUnchanged': True, 'commands': commands, 'powerlineFinalSha256': hashlib.sha256(replacement).hexdigest()}
(out / 'NPM-REPACK.json').write_text(json.dumps(report, indent=2), encoding='utf8')
(out / 'NPM-FINAL-MEMBERS.json').write_text(json.dumps(after_members, indent=2), encoding='utf8')
print(json.dumps({k: v for k, v in report.items() if k != 'commands'}))
