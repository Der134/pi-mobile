#!/usr/bin/env python3
"""Host-only controlled-transport tests, with archived R6 bytes; never calls ADB."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import uuid
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('collector', HERE / 'collect_events.py')
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
rawdir = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/raw/device')
events = (rawdir / 'events-20261106T184742.jsonl').read_bytes()
sample_bytes = (c.prep.BASE / 'sample.initial.ts').read_bytes()
first = json.loads(events.splitlines()[0]); second = json.loads(events.splitlines()[1])
pkg = 'com.pipocket.pipoc.ds2r4.debug'; cwd = second['data']['cwd']
session = 'files/pihome/sessions/--storage-emulated-0-Android-data-com.pipocket.pipoc.ds2r4.debug-files-project-ds2r4--/2026-11-06T09-53-07-035Z_01a1b046-b785-73cc-a775-3b44f40d8e89.jsonl'
session_bytes = (rawdir / ('session-20261106T184742-' + Path(session).name)).read_bytes()
pid = str(first['data']['pid']); starttime = str(first['data']['starttime']); uid = int(first['data']['uid'])
process = {'pid': int(pid), 'uid': uid, 'starttime': starttime, 'cmdline_sha256': c.prep.sha(b'/data/libnode.so\x00pi\x00')}
binding = {'owner': {'package': pkg, 'workspace': cwd},
           'ids': {'run_id': first['run_id'], 'nonce': first['nonce'], 'series_id': first['series_id']},
           'process': process, 'fixture': 'matrix', 'fixture_sha256': c.prep.EXTENSIONS['matrix'][1], 'session': session}


class Fake:
    def __init__(self): self.events = [events]; self.calls = 0; self.fail_session = False; self.fail_proc = False
    def run(self, *args, data=None):
        assert args[0] == 'exec-out'
        if args[1:3] == ('cat', cwd + '/device-events.jsonl'):
            value = self.events[min(self.calls, len(self.events) - 1)]; self.calls += 1; return value
        if args[1:3] == ('cat', cwd + '/sample.ts'): return sample_bytes
        assert args[1:4] == ('run-as', pkg, 'cat')
        path = args[4]
        if path == session:
            if self.fail_session: raise RuntimeError('injected session read failure')
            return session_bytes
        if path == '/proc/' + pid + '/cmdline':
            if self.fail_proc: raise RuntimeError('injected process failure')
            return b'/data/libnode.so\x00pi\x00'
        if path == '/proc/' + pid + '/status': return ('Uid:\t%d\t%d\t%d\t%d\n' % ((uid,) * 4)).encode()
        if path == '/proc/' + pid + '/stat':
            fields = ['S'] + ['1'] * 19; fields[19] = starttime
            return (pid + ' (pi) ' + ' '.join(fields)).encode()
        raise AssertionError(path)


checks = []
def check(name, fn):
    try:
        if fn() is False: raise AssertionError('false')
        checks.append({'name': name, 'pass': True})
    except Exception as e: checks.append({'name': name, 'pass': False, 'error': repr(e)})
def rejects(fn):
    try: fn()
    except (ValueError, RuntimeError, FileExistsError): return True
    return False

base = Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
work = base / ('lead-ds2-capture-test-' + uuid.uuid4().hex); work.mkdir()
fake = Fake()
check('output_restricted_to_d_workspace', lambda: c.validate_output(work / 'new') == work / 'new' and rejects(lambda: c.validate_output(HERE.parent / 'outside')))
check('real_partial_events_are_not_passed', lambda: c.classify(events, binding)['status'] != 'REVIEW_REQUIRED')
check('session_header_uses_actual_archived_file', lambda: c.inspect_session(session_bytes, session, cwd)['active_session_binding'] == 'UNVERIFIED')
check('session_other_cwd_rejected', lambda: rejects(lambda: c.inspect_session(session_bytes, session, cwd + '-other')))
check('foreign_session_path_rejected', lambda: rejects(lambda: c.safe_session('files/pihome/sessions/../auth.json')))
check('different_pid_rejected', lambda: rejects(lambda: c.process_identity(fake, pkg, 'bad-pid', uid)))
check('wrong_uid_rejected', lambda: rejects(lambda: c.process_identity(fake, pkg, pid, uid + 1)))
output = work / 'snapshots'
with patch.object(c.time, 'sleep', lambda _: None): c.collect(fake, binding, output, 2, 1)
captured = sorted(output.glob('*-events.jsonl'))
check('two_distinct_raw_snapshots_exact_bytes', lambda: len(captured) == 2 and all(x.read_bytes() == events for x in captured))
check('controlled_sample_snapshots_are_byte_exact', lambda: all(x.read_bytes() == sample_bytes for x in output.glob('*-sample.ts')) and len(list(output.glob('*-sample.ts'))) == 2)
check('existing_capture_directory_rejected', lambda: rejects(lambda: c.collect(fake, binding, output, 1, 1)))
bad = Fake(); bad.events = [events, events[:-1] + b'changed\n']
with patch.object(c.time, 'sleep', lambda _: None):
    check('changed_stream_rejected_and_both_snapshots_preserved', lambda: rejects(lambda: c.collect(bad, binding, work / 'changed', 2, 1)) and len(list((work / 'changed').glob('*-events.jsonl'))) == 2)
bad2 = Fake(); bad2.fail_session = True
check('session_failure_keeps_original_event_and_metadata', lambda: rejects(lambda: c.collect(bad2, binding, work / 'session-failure', 1, 1)) and len(list((work / 'session-failure').glob('*-events.jsonl'))) == 1 and len(list((work / 'session-failure').glob('*-event-metadata.json'))) == 1)
bad3 = Fake(); bad3.fail_proc = True
check('inaccessible_process_rejected', lambda: rejects(lambda: c.collect(bad3, binding, work / 'proc-failure', 1, 1)))
report = HERE.parent / 'checks/COLLECT-HOST-v2.json'
with report.open('x', encoding='utf-8') as f:
    json.dump({'classification': 'HOST CONTROLLED TRANSPORT; NO ADB', 'checks': checks}, f, indent=2); f.write('\n')
if work.resolve().parent != base: raise RuntimeError('bad cleanup target')
shutil.rmtree(work)
with (HERE.parent / 'checks/COLLECT-HOST-v2-CLEANUP.json').open('x', encoding='utf-8') as f:
    json.dump({'owned_root': str(work), 'absent_after': not work.exists()}, f, indent=2); f.write('\n')
print(json.dumps({'checks': checks, 'report': str(report)}, indent=2))
raise SystemExit(0 if all(x['pass'] for x in checks) else 1)
