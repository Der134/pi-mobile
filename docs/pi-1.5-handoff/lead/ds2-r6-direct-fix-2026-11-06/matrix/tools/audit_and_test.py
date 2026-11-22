#!/usr/bin/env python3
"""Read only prior delivery artifacts; exercise capture using a task-owned directory."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import uuid
import xml.etree.ElementTree as ET

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('gate', here / 'evidence_gate.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
r6 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6')
r5 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R4')
target = 'ae2f21252ce3788ba5a476c4546e1566061082668bc52f64b6ce2c0f5541ae9f'
original = r6 / 'raw/device/events-20261106T184742.jsonl'
initial = original.read_bytes()
out = {'input_sha256': hashlib.sha256(initial).hexdigest(), 'scopes': [], 'matches': [], 'jsonl_event_streams': [], 'session_files': []}
for folder in (r6 / 'raw/device', r5 / 'raw/device'):
    if not folder.is_dir():
        out['scopes'].append({'path': str(folder), 'exists': False})
        continue
    files = [p for p in folder.rglob('*') if p.is_file()]
    out['scopes'].append({'path': str(folder), 'files': len(files), 'exists': True})
    for p in files:
        if p.stat().st_size == 47965:
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            out['matches'].append({'path': str(p), 'sha256': h, 'matches_old': h == target})
        if p.suffix.lower() == '.jsonl' and ('event' in p.name.lower()):
            try:
                result = gate.inspect_events(p.read_bytes())
                out['jsonl_event_streams'].append({'path': str(p), **result})
            except OSError as e:
                out['jsonl_event_streams'].append({'path': str(p), 'read_error': str(e)})
        if p.suffix.lower() == '.jsonl' and ('session' in p.name.lower()):
            raw = p.read_bytes()
            markers = ('fixture_final', 'restored', 'lens_diagnostic_mark', '8c5894ba5ccaadc2e951bb40fbe2913368e99c267f86c2b16b9f50e185d39674')
            out['session_files'].append({'path': str(p), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
                                         'literal_marker_counts': {m: raw.count(m.encode()) for m in markers}})
checks = []
def check(name, condition):
    checks.append({'name': name, 'pass': bool(condition)})
base = Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
testroot = base / ('lead-ds2-matrix-' + uuid.uuid4().hex)
testroot.mkdir()
attempt = gate.create_attempt(testroot, {'device': 'host-test-only', 'package': 'fixture-only',
                                       'apk_sha256': 'a' * 64, 'fixture_sha256': 'b' * 64})
one = gate.capture(attempt, 'event', initial)
two = gate.capture(attempt, 'event', initial)
check('same-label-two-independent-byte-exact-captures', one['path'] != two['path'] and one['sha256'] == out['input_sha256'] == two['sha256'])
actual = gate.inspect_events(initial)
check('actual-incomplete-two-records-remain-unknown', actual['complete'] is False and actual['event_types'].get('tool_result', 0) == 0)
check('partial-line-is-rejected', 'missing-final-newline' in gate.inspect_events(initial[:-1])['errors'])
lines = initial.splitlines()
second = json.loads(lines[1]); second['run_id'] = 'injected-mismatch'
mixed = lines[0] + b'\n' + json.dumps(second).encode() + b'\n'
check('different-run-is-rejected', 'missing-or-mixed-run-identity' in gate.inspect_events(mixed)['errors'])
second['run_id'] = json.loads(lines[0])['run_id']; second['seq'] = 4
gap = lines[0] + b'\n' + json.dumps(second).encode() + b'\n'
check('sequence-gap-is-rejected', 'noncontiguous-sequence' in gate.inspect_events(gap)['errors'])
try:
    gate.create_attempt(testroot, {'device': 'host-test-only'})
    check('missing-binding-is-rejected', False)
except ValueError:
    check('missing-binding-is-rejected', True)
try:
    gate.capture(attempt, '../overwrite', initial)
    check('path-traversal-is-rejected', False)
except ValueError:
    check('path-traversal-is-rejected', True)
ui = r6 / 'raw/device/a1.xml'
tree = ET.fromstring(ui.read_bytes())
edits = [n for n in tree.iter('node') if n.get('class') == 'android.widget.EditText']
check('archived-ui-has-one-composer', len(edits) == 1)
if len(edits) == 1:
    node = edits[0]
    # Mutated variants exercise guard behaviour; they are not live device evidence.
    pkg = 'com.pipocket.pipoc.ds2r4.debug'
    node.set('package', pkg); node.set('focused', 'true'); node.set('text', 'matrix')
    sample = ET.tostring(tree, encoding='utf-8')
    check('composer-exact-text-can-pass-guard', bool(gate.composer_readback(sample, pkg, pkg, 'matrix')))
    for test_name, fg, expected in [('wrong-text-refused', pkg, 'not-matrix'), ('wrong-foreground-refused', 'other.package', 'matrix')]:
        try:
            gate.composer_readback(sample, fg, pkg, expected)
            check(test_name, False)
        except ValueError:
            check(test_name, True)
    node.set('focused', 'false')
    try:
        gate.composer_readback(ET.tostring(tree, encoding='utf-8'), pkg, pkg, 'matrix')
        check('unfocused-composer-refused', False)
    except ValueError:
        check('unfocused-composer-refused', True)
out['host_tests'] = checks
out['all_host_tests_pass'] = all(c['pass'] for c in checks)
dest = Path(sys.argv[1])
dest.parent.mkdir(parents=True, exist_ok=True)
with dest.open('x', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write('\n')
json.loads(dest.read_text(encoding='utf-8'))
if testroot.resolve().parent != base or not testroot.name.startswith('lead-ds2-matrix-'):
    raise RuntimeError('unexpected task root')
shutil.rmtree(testroot)
cleanup = {'owned_task_root': str(testroot), 'absent_after': not testroot.exists()}
with (dest.parent / ('CLEANUP-' + dest.stem + '.json')).open('x', encoding='utf-8', newline='\n') as f:
    json.dump(cleanup, f, indent=2)
    f.write('\n')
print(json.dumps({'output': str(dest), 'checks': checks, 'scopes': out['scopes'], 'matches': out['matches'], 'cleanup': cleanup}, ensure_ascii=False, indent=2))
sys.exit(0 if out['all_host_tests_pass'] else 1)
