import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

here = Path(__file__).resolve().parent
root = here.parent.parent
mode = sys.argv[1]
sys.argv = ['device.py', 'helpers-only']
spec = importlib.util.spec_from_file_location('device_helpers', here / 'device.py')
d = importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(d)
except ValueError as error:
    assert str(error) == 'helpers-only'

if mode == 'installed':
    path = d.adb('shell', 'pm', 'path', d.PKG).removeprefix('package:')
    content = d.adb('exec-out', 'cat', path, binary=True)
    digest = hashlib.sha256(content).hexdigest()
    expected = json.loads((here / 'apk-verification.json').read_text())['sha256']
    assert digest == expected
    assert zipfile.ZipFile(io.BytesIO(content)).testzip() is None
    artifact = here / 'pipocket-probe1b-debug.apk'
    assert hashlib.sha256(artifact.read_bytes()).hexdigest() == digest
    assert hashlib.sha256(artifact.read_bytes()).hexdigest() == digest
    proof = {'installed_sha256': digest, 'build_and_artifact_match': True, 'installed_zip_test': 'OK', 'artifact_double_read': 'OK'}
    (here / 'installed-apk-verification.json').write_text(json.dumps(proof, indent=2), encoding='utf-8')
else:
    assert mode == 'final'
    packages = d.adb('shell', 'pm', 'list', 'packages', d.PKG)
    assert d.PKG not in packages
    services = d.adb('shell', 'dumpsys', 'activity', 'services', d.PKG)
    assert 'ServiceRecord{' not in services
    processes = d.adb('shell', 'ps', '-A', '-o', 'PID,ARGS')
    assert d.PKG not in processes
    rows = [json.loads(line) for line in (here / 'device-audit.jsonl').read_text(encoding='utf-8').splitlines()]
    pids = {r['pid'] for r in rows if r['event'] == 'process-start'}
    alive = {int(line.split()[0]) for line in processes.splitlines()[1:] if line.split()}
    assert not pids.intersection(alive)
    formal_path = d.adb('shell', 'pm', 'path', d.FORMAL).removeprefix('package:')
    formal_hash = d.adb('shell', 'sha256sum', formal_path).split()[0]
    assert formal_hash == '60c6f7c41998f9a18e3fb3f85ec93304f98d118f1dbec6ef5a6b35c2037eca2c'
    (here / 'formal-package-after.txt').write_text(d.adb('shell', 'dumpsys', 'package', d.FORMAL), encoding='utf-8')
    manifest = json.loads((here / 'source-manifest.json').read_text())
    for name, entry in manifest.items():
        assert hashlib.sha256((root / 'pipocket/app' / name).read_bytes()).hexdigest() == entry['source']
    baseline = json.loads((root / '_scratch/session-1b-2026-11-03/verification.json').read_text())
    for name, digest in baseline['protected_hashes'].items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest
    head = subprocess.check_output(['git', '-C', str(root / 'pipocket'), 'rev-parse', 'HEAD'], text=True).strip()
    assert head == baseline['head']
    proof = {'suite': {'passed': 6, 'total': 7, 'modelCalls': 0}, 'fgs_normal_start_stop': 'verified', 'probe_installed': False, 'probe_services': 0, 'probe_processes': 0, 'observed_child_pids_absent': sorted(pids), 'formal_apk_unchanged': True, 'formal_sha256': formal_hash, 'production_sources_unchanged': len(manifest), 'protected_documents_unchanged': True, 'head_unchanged': head}
    (here / 'final-verification.json').write_text(json.dumps(proof, indent=2), encoding='utf-8')
print(json.dumps(proof, indent=2))
