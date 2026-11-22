from pathlib import Path
import datetime
import hashlib
import json
import subprocess

out = Path(__file__).resolve().parent
project = out.parents[3]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

rows = []
for name in ['DS1-R1', 'DS2-R1', 'DS3-R1']:
    root = project / 'docs/pi-1.5-handoff/deepseek-workers' / name
    manifest = root / 'SHA256.json'
    data = json.loads(manifest.read_text(encoding='utf-8-sig'))
    members = data.get('files', data.get('rows', data.get('members')))
    errors, names = [], []
    for repeat in range(2):
        for item in members:
            rel = item['path']
            path = root / rel
            assert path.resolve().is_relative_to(root.resolve())
            if repeat == 0:
                names.append(rel.replace('\\', '/'))
            if not path.is_file() or sha(path) != item['sha256'].lower() or path.stat().st_size != item['bytes']:
                errors.append({'repeat': repeat, 'path': rel})
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p != manifest}
    entry = {'worker': name, 'manifestSha256': sha(manifest), 'rows': len(members), 'doubleRead': True, 'errors': errors, 'unlisted': sorted(actual - set(names)), 'missing': sorted(set(names) - actual), 'duplicates': len(names) - len(set(names))}
    assert not errors and not entry['unlisted'] and not entry['missing'] and entry['duplicates'] == 0
    rows.append(entry)

source = project / 'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert sha(source) == '9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
verification = json.loads((out / 'small-fixes/VERIFICATION.json').read_text(encoding='utf8'))
for item in verification['files']:
    assert sha(out / 'small-fixes/files' / item['owner'] / item['path']) == item['afterSha256']
for name in ['RETURN-DS1-R2.md', 'RETURN-DS2-R2.md', 'RETURN-DS3-R2.md']:
    text = (out / name).read_text(encoding='utf8')
    assert '## 共用执行纪律（已完整放入本提示词）' in text and '19.' in text
assert json.loads((out / 'STACK-green.json').read_text(encoding='utf8'))['exit'] == 0
assert 'No issues found!' in (out / 'ANALYZE.stdout').read_text(encoding='utf8').splitlines()
assert json.loads((out / 'DS1-R1-EXCEPTION-PROOF.json').read_text(encoding='utf8'))['appFieldLost']
assert json.loads((out / 'WRAPPER-AST.json').read_text(encoding='utf-8-sig'))['errorCount'] == 0
negative = json.loads((out / 'WRAPPER-negatives-final.json').read_text(encoding='utf8'))
assert negative['tests'] == negative['passed'] == 18 and negative['realSubprocessCalls'] == 0
archive = json.loads((out / 'WRAPPER-module-green.json').read_text(encoding='utf8'))
assert archive['allAssertionsPass'] and len(archive['assertions']) == 9

statuses = []
for label, repo in [('root', project), ('app', project / 'pipocket')]:
    result = subprocess.run(['git', '-C', str(repo), 'status', '--porcelain=v1', '-uno'], capture_output=True)
    assert result.returncode == 0
    (out / (label + '-status-after.txt')).write_bytes(result.stdout)
    baseline = (out / (label + '-status-before.txt')).read_bytes()
    statuses.append({'repo': label, 'trackedStatusSameAsStart': result.stdout == baseline})
    if label == 'app':
        assert result.stdout == baseline == b''
write = {'at': datetime.datetime.now().astimezone().isoformat(), 'inputManifests': rows, 'membersVerified': sum(r['rows'] for r in rows), 'originalDeliveriesUnchanged': True, 'sourceSha256': sha(source), 'smallFixFiles': len(verification['files']), 'runtimeStackGreenExit': 0, 'analyzeText': 'No issues found!', 'ds3Negatives': '18/18', 'ds3ArchivedAssertions': '9/9', 'wrapperExecuted': False, 'wholeCombinedLogicSuiteRerunByLeader': False, 'deviceActions': 0, 'repoStatuses': statuses, 'projectDocumentEdits': 'PROJECT-RECORD-CHANGES.json'}
(out / 'FINAL-VERIFICATION.json').write_text(json.dumps(write, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps({'members': write['membersVerified'], 'originalDeliveriesUnchanged': True, 'statuses': statuses, 'smallFixFiles': write['smallFixFiles']}))
