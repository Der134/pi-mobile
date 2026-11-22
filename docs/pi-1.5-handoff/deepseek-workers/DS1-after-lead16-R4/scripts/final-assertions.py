"""DS1-R4 final assertions: fixed inputs unchanged, product source and original test files byte-identical,
and an explicit inventory of every file this round added to the extracted tree.

FACT scope: compares the sealed candidate-source.zip (read-only) against the extracted copy in the DS1-R4
task root. Added files are listed by category; anything unexpected is a failure.
"""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path('D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
REPO = ROOT / 'repo'
EXPECT = {
    'app/assets/engine/pi.tgz': '0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505',
    'app/assets/engine/npm.tgz': 'cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866',
    'app/assets/engine/engine_manifest.json': '31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2',
}
ALLOWED_ADDED = {
    'app/android/local.properties': 'rebuilt machine-local build path file (omitted from sealed ZIP)',
    'ondevice-android/template-compose/local.properties': 'rebuilt machine-local build path file (omitted from sealed ZIP)',
    'ondevice-android/template-gradle/local.properties': 'rebuilt machine-local build path file (omitted from sealed ZIP)',
    'app/test/host/r2_gate_fail_test.dart': 'DS1 self-created gate probe (not product source)',
    'app/test/host/r2_gate_duplicate_name_test.dart': 'DS1 self-created gate probe (not product source)',
    'app/test/host/r2_gate_missing_done_test.dart': 'DS1 self-created gate probe (not product source)',
    'app/test/host/r2_gate_hard_timeout_test.dart': 'DS1 self-created gate probe (not product source)',
}
GENERATED_PREFIXES = ('.dart_tool/', 'app/.dart_tool/', 'app/build/', 'build/', '.packages', 'app/.packages')
rep = {'zip': str(ZIP).replace('\\', '/'), 'repo': str(REPO).replace('\\', '/')}
zf = zipfile.ZipFile(ZIP)
members = {i.filename.replace('\\', '/').rstrip('/'): i for i in zf.infolist() if not i.is_dir()}
rep['zipMembers'] = len(members)
sha_cache = {}


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


mismatch = []
for name in members:
    target = REPO / name
    if not target.is_file():
        mismatch.append({'file': name, 'why': 'missing in extracted tree'})
        continue
    data = target.read_bytes()
    zdata = zf.read(members[name].filename)
    if sha_bytes(data) != sha_bytes(zdata):
        mismatch.append({'file': name, 'why': 'bytes differ from sealed ZIP member'})
rep['zipMemberMismatches'] = mismatch
rep['exactAssertions'] = {}
for rel in ('app/test/host/leader_settings_closeout_test.dart', 'app/test/host/ds1_r2_exception_host.dart'):
    if rel in members:
        zdata = zf.read(members[rel].filename)
        disk = (REPO / rel).read_bytes() if (REPO / rel).is_file() else b''
        rep['exactAssertions'][rel] = {
            'inZip': True, 'zipSha256': sha_bytes(zdata), 'diskSha256': sha_bytes(disk), 'bytes': len(disk),
            'identical': sha_bytes(zdata) == sha_bytes(disk),
        }
    else:
        rep['exactAssertions'][rel] = {'inZip': False}
# product source scope: app/lib/** must be byte-identical (it is covered by the loop above, named separately)
lib_members = [n for n in members if n.startswith('app/lib/')]
rep['productSource'] = {'appLibMembers': len(lib_members), 'allIdentical': all((REPO / n).is_file() and sha_bytes((REPO / n).read_bytes()) == sha_bytes(zf.read(members[n].filename)) for n in lib_members)}
# inventory of files present on disk but not in the ZIP
disk_files = []
for p in REPO.rglob('*'):
    if p.is_file():
        disk_files.append(str(p.relative_to(REPO)).replace('\\', '/'))
added = sorted(set(disk_files) - set(members))
added_recs = []
for name in added:
    if name in ALLOWED_ADDED:
        added_recs.append({'path': name, 'category': 'allowed-added', 'note': ALLOWED_ADDED[name], 'sha256': hashlib.sha256((REPO / name).read_bytes()).hexdigest()})
    elif any(name.startswith(p) or name == p for p in GENERATED_PREFIXES):
        added_recs.append({'path': name, 'category': 'generated-by-toolchain', 'note': 'dart/flutter generated artifact, not delivered'})
    else:
        added_recs.append({'path': name, 'category': 'UNEXPECTED', 'note': 'not in allowed list'})
rep['addedFiles'] = added_recs
rep['unexpectedAdded'] = [r['path'] for r in added_recs if r['category'] == 'UNEXPECTED']
rep['assetHashes'] = {}
for rel, want in EXPECT.items():
    p = REPO / rel
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    rep['assetHashes'][rel] = {'sha256': got, 'match': got == want}
rep['ok'] = (
    len(mismatch) == 0
    and rep['productSource']['allIdentical']
    and all(v.get('identical') for v in rep['exactAssertions'].values())
    and all(v['match'] for v in rep['assetHashes'].values())
    and len(rep['unexpectedAdded']) == 0
)
out = ROOT / 'checks/ORIGINAL-ASSERTIONS-R4.json'
out.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({
    'ok': rep['ok'], 'zipMembers': rep['zipMembers'], 'zipMemberMismatches': len(mismatch),
    'appLibMembers': rep['productSource']['appLibMembers'], 'productSourceIdentical': rep['productSource']['allIdentical'],
    'exactAssertions': {k: v.get('identical') for k, v in rep['exactAssertions'].items()},
    'addedFiles': len(added_recs), 'unexpectedAdded': rep['unexpectedAdded'], 'assetsMatch': all(v['match'] for v in rep['assetHashes'].values()),
}, ensure_ascii=False))
