#!/usr/bin/env python3
"""Read-only emulator capture: independent byte snapshots, no ADB at import time."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('device_prepare_v2', HERE / 'device_prepare_v2.py')
prep = importlib.util.module_from_spec(spec); spec.loader.exec_module(prep)
spec2 = importlib.util.spec_from_file_location('evidence_gate', HERE / 'evidence_gate.py')
gate = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(gate)
DS6 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/ds6')
sys.path.insert(0, str(DS6))
import ds6_events

INITIAL = prep.WORKSPACE_FILES['sample.initial.ts']
MAX_BYTES = 64 * 1024 * 1024


def source_receipts(workspace_receipt, ext_receipt):
    w = json.loads(Path(workspace_receipt).read_text(encoding='utf-8'))
    e = json.loads(Path(ext_receipt).read_text(encoding='utf-8'))
    required = ('package', 'workspace', 'apk_sha256', 'run_id', 'nonce_sha256', 'series_id')
    if w.get('status') != 'complete' or any(not w.get('owner', {}).get(k) for k in required):
        raise ValueError('workspace receipt is not complete/bound')
    owner = w['owner']
    if w.get('workspace') != owner['workspace']:
        raise ValueError('workspace receipt path mismatch')
    if (e.get('package'), e.get('apk_sha256')) != (owner['package'], owner['apk_sha256']):
        raise ValueError('extension receipt belongs to another package/APK')
    if e.get('fixture') not in prep.EXTENSIONS or e.get('sha256') != prep.EXTENSIONS[e['fixture']][1]:
        raise ValueError('extension fixture is not a fixed input')
    if not re.fullmatch(r'files/pihome/extensions/ds2-probe-[a-f0-9]{32}\.ts', e.get('target', '')):
        raise ValueError('extension path not a named owned probe')
    return w, e


def safe_session(path):
    if not re.fullmatch(r'files/pihome/sessions/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+\.jsonl', path):
        raise ValueError('session must be one explicit App session JSONL path')
    if any(x in ('.', '..') for x in path.split('/')):
        raise ValueError('invalid session path')
    return path


def read_raw(adb, *args):
    try:
        data = adb.run('exec-out', *args)
    except Exception as e:
        # Never echo a partially read session or process command line on failure.
        raise RuntimeError('raw device read failed (%s)' % type(e).__name__) from None
    if len(data) > MAX_BYTES:
        raise ValueError('input exceeds capture limit')
    return data


def process_identity(adb, pkg, pid, uid):
    if not re.fullmatch(r'[1-9][0-9]{0,9}', pid):
        raise ValueError('PID must be a decimal positive integer')
    stat = read_raw(adb, 'run-as', pkg, 'cat', '/proc/' + pid + '/stat').decode('utf-8', 'strict')
    end = stat.rfind(')')
    fields = stat[end + 2:].split() if end >= 0 else []
    if not stat.startswith(pid + ' ') or len(fields) < 20 or not fields[19].isdigit():
        raise RuntimeError('process stat is incomplete')
    status = read_raw(adb, 'run-as', pkg, 'cat', '/proc/' + pid + '/status').decode('utf-8', 'strict')
    match = re.search(r'^Uid:\s+(\d+)', status, re.M)
    if not match or int(match.group(1)) != uid:
        raise RuntimeError('process UID does not belong to target package')
    cmd = read_raw(adb, 'run-as', pkg, 'cat', '/proc/' + pid + '/cmdline')
    if not cmd or not re.search(rb'libnode\.so|(?:^|[/\x00 ])node(?:\x00| |$)|cli\.js|pi-apk', cmd, re.I):
        raise RuntimeError('PID is not a verifiable engine process')
    return {'pid': int(pid), 'uid': uid, 'starttime': fields[19], 'cmdline_sha256': prep.sha(cmd)}


def bound_device(adb, w, e, pid, session):
    owner, pkg, workspace = w['owner'], w['owner']['package'], w['workspace']
    prep.check_inputs(adb.serial, pkg, owner['apk_sha256'], workspace)
    if e.get('serial') != adb.serial:
        raise ValueError('extension receipt serial mismatch')
    package_binding = prep.validate_device(adb, pkg, owner['apk_sha256'])
    device_owner = json.loads(read_raw(adb, 'cat', workspace + '/.ds2-owner.json'))
    if device_owner != owner:
        raise RuntimeError('device workspace owner marker mismatch')
    ids = {}
    for key, filename in [('run_id', 'run-id.txt'), ('nonce', 'run-nonce.txt'), ('series_id', 'series-id.txt')]:
        ids[key] = read_raw(adb, 'cat', workspace + '/' + filename).decode('utf-8', 'strict').strip()
    if ids['run_id'] != owner['run_id'] or ids['series_id'] != owner['series_id'] or prep.sha(ids['nonce'].encode()) != owner['nonce_sha256']:
        raise RuntimeError('device workspace run identities mismatch')
    prep.verify_extension_directory(adb, pkg)
    output = prep.run_as(adb, pkg, 'sha256sum ' + e['target']).split()
    if not output or output[0] != e['sha256']:
        raise RuntimeError('loaded fixture byte identity mismatch')
    safe_session(session)
    dirs = ['files', 'files/pihome', 'files/pihome/sessions', session.rsplit('/', 1)[0], session]
    for path in dirs:
        if prep.run_as(adb, pkg, 'if [ -L ' + path + ' ]; then echo LINK; else echo OK; fi') != 'OK':
            raise RuntimeError('session path contains a symlink')
    proc = process_identity(adb, pkg, pid, package_binding['uid'])
    return {'owner': owner, 'ids': ids, 'process': proc, 'fixture': e['fixture'], 'fixture_sha256': e['sha256'], 'session': session}


def write_once(path, raw):
    with Path(path).open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    again = Path(path).read_bytes()
    if again != raw:
        raise IOError('capture readback mismatch')
    return {'path': str(path), 'bytes': len(raw), 'sha256': prep.sha(raw)}


def inspect_session(raw, path, workspace):
    try:
        first = json.loads(raw.splitlines()[0])
    except (IndexError, ValueError, UnicodeDecodeError) as e:
        raise RuntimeError('invalid session header') from e
    ident = first.get('id')
    if (first.get('type') != 'session' or first.get('cwd') != workspace or not isinstance(ident, str)
            or not Path(path).name.endswith('_' + ident + '.jsonl')):
        raise RuntimeError('session header identity/cwd mismatch')
    return {'id': ident, 'cwd': workspace, 'active_session_binding': 'UNVERIFIED'}


def validate_output(path):
    base = Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
    candidate = Path(path)
    parent = candidate.parent.resolve(strict=True)
    if not parent.is_relative_to(base) or not re.fullmatch(r'[A-Za-z0-9_-]+', candidate.name):
        raise ValueError('capture directory must be new and under the project D workspace')
    if candidate.exists():
        raise FileExistsError('capture directory already exists')
    return candidate


def classify(raw, binding):
    parsed = gate.inspect_events(raw)
    identity = [binding['ids'][k] for k in ('run_id', 'nonce', 'series_id')]
    if parsed['errors'] or parsed['run_identity'] != identity:
        return {'status': 'UNKNOWN', 'reason': 'incomplete/mixed/unbound event stream', 'parsed': parsed}
    events = [json.loads(line) for line in raw.splitlines()]
    starts = [e.get('data') or {} for e in events if e.get('type') == 'fixture_start']
    if len(starts) != 1 or starts[0].get('pid') != binding['process']['pid'] or str(starts[0].get('starttime')) != binding['process']['starttime']:
        return {'status': 'UNKNOWN', 'reason': 'event process generation mismatch', 'parsed': parsed}
    if any(e.get('type') in ('blocked', 'error') for e in events):
        return {'status': 'NOT_PASSED', 'reason': 'fixture reports blocked/error', 'parsed': parsed}
    if binding['fixture'] == 'matrix':
        original = ds6_events.verify_matrix(events, INITIAL)
        return {'status': 'REVIEW_REQUIRED' if original['verdict'] == 'PASS' else 'NOT_PASSED',
                'scope': 'original event checker only; not App/device acceptance', 'original_checker': original}
    marks = [e for e in events if e.get('type') == 'disposition']
    results = [e for e in events if e.get('type') == 'tool_result' and (e.get('data') or {}).get('toolName') == 'lens_diagnostic_mark']
    ids = [e for e in events if e.get('type') == 'identity']
    restored = [e for e in events if e.get('type') == 'restored']
    finals = [e for e in events if e.get('type') == 'fixture_final']
    pairs = [(r.get('data') or {}, d.get('data') or {}) for r in results for d in marks if (r.get('data') or {}).get('callId') == (d.get('data') or {}).get('callId')]
    defer = [d for r, d in pairs if d.get('kind') == 'defer' and r.get('isError') is False and d.get('shaBefore') == d.get('shaAfter')]
    suppress = [d for r, d in pairs if d.get('kind') == 'suppress' and r.get('isError') is False and d.get('commentInserted') is True and d.get('shaBefore') != d.get('shaAfter')]
    checks = {'identity': bool(ids), 'defer_preserved_bytes': bool(defer), 'suppress_wrote_comment': bool(suppress),
              'restored_initial': bool(restored) and (restored[-1].get('data') or {}).get('sha256') == INITIAL,
              'final_initial': bool(finals) and (finals[-1].get('data') or {}).get('sampleSha256') == INITIAL,
              'final_last': bool(finals) and events[-1].get('type') == 'fixture_final'}
    return {'status': 'UNKNOWN', 'reason': 'mark evidence requires original semantic and device review', 'preliminary_checks': checks, 'parsed': parsed}


def collect(adb, binding, output, polls, interval):
    output = Path(output)
    output.mkdir()  # exclusive: do not reuse a previous capture directory
    start = dict(binding); start['ids'] = dict(binding['ids'], nonce_sha256=prep.sha(binding['ids']['nonce'].encode()))
    del start['ids']['nonce']
    write_once(output / 'binding.json', (json.dumps(start, indent=2) + '\n').encode())
    previous = None
    for n in range(1, polls + 1):
        if n > 1: time.sleep(interval)
        prefix = '%04d-%s' % (n, uuid.uuid4().hex)
        pre = process_identity(adb, binding['owner']['package'], str(binding['process']['pid']), binding['process']['uid'])
        if pre != binding['process']:
            raise RuntimeError('engine generation changed')
        events = read_raw(adb, 'cat', binding['owner']['workspace'] + '/device-events.jsonl')
        event_file = write_once(output / (prefix + '-events.jsonl'), events)
        write_once(output / (prefix + '-event-metadata.json'), (json.dumps({'event': event_file, 'process_before': pre, 'session_binding': 'UNVERIFIED'}, indent=2) + '\n').encode())
        if previous is not None and not events.startswith(previous):
            raise RuntimeError('event stream changed or shrank; captured bytes retained')
        previous = events
        session = read_raw(adb, 'run-as', binding['owner']['package'], 'cat', binding['session'])
        session_file = write_once(output / (prefix + '-session.jsonl'), session)
        session_info = inspect_session(session, binding['session'], binding['owner']['workspace'])
        sample = read_raw(adb, 'cat', binding['owner']['workspace'] + '/sample.ts')
        sample_file = write_once(output / (prefix + '-sample.ts'), sample)
        post = process_identity(adb, binding['owner']['package'], str(binding['process']['pid']), binding['process']['uid'])
        if post != pre:
            raise RuntimeError('engine changed during capture; saved bytes not accepted')
        verdict = classify(events, binding)
        if verdict['status'] == 'REVIEW_REQUIRED' and sample_file['sha256'] != INITIAL:
            verdict['status'] = 'NOT_PASSED'
            verdict['reason'] = 'independent sample readback does not match initial bytes'
        snapshot = {'event': event_file, 'session': session_file, 'session_info': session_info,
                    'sample': sample_file, 'process': post, 'verdict': verdict}
        write_once(output / (prefix + '-metadata.json'), (json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n').encode())
        print(json.dumps({'snapshot': n, 'bytes': len(events), 'status': verdict['status']}, ensure_ascii=False), flush=True)
        if verdict['status'] == 'REVIEW_REQUIRED':
            break
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for x in ('adb', 'serial', 'workspace-receipt', 'extension-receipt', 'pid', 'session', 'out'): p.add_argument('--' + x, required=True)
    p.add_argument('--polls', type=int, default=1); p.add_argument('--interval', type=float, default=3)
    a = p.parse_args()
    if not 1 <= a.polls <= 300 or not 1 <= a.interval <= 60:
        raise ValueError('invalid polling limits')
    w, e = source_receipts(a.workspace_receipt, a.extension_receipt)
    adb = prep.Adb(a.adb, a.serial)
    binding = bound_device(adb, w, e, a.pid, a.session)
    collect(adb, binding, validate_output(a.out), a.polls, a.interval)


if __name__ == '__main__':
    main()
