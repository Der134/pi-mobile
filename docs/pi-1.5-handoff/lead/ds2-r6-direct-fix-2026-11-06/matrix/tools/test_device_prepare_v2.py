#!/usr/bin/env python3
"""Host-only controlled transport tests; this script never invokes adb."""
import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import uuid
from unittest.mock import patch
from subprocess import CompletedProcess

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('prepare', here / 'device_prepare_v2.py')
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
pkg = 'com.pipocket.pipoc.ds2r4.debug'
workspace = '/storage/emulated/0/Android/data/' + pkg + '/files/ds2-probe-' + 'a' * 32
apk = 'b' * 64


class Fake:
    def __init__(self):
        self.serial = 'emulator-5608'; self.files = {}; self.dirs = set(); self.engine = False
        self.qemu = '1'; self.apk = apk; self.calls = []; self.links = set(); self.full_engine = False; self.cmdline_fail = False

    def installed_apk_sha(self, path):
        return self.apk

    def run(self, *args, data=None):
        self.calls.append((args, data is not None))
        assert args[0] == 'shell'
        cmd = args[1]
        if cmd == 'getprop ro.kernel.qemu': return self.qemu.encode()
        if cmd == 'pm path ' + pkg: return b'package:/data/app/demo/base.apk\n'
        if cmd == 'ps -A -o UID,PID,ARGS':
            return (('UID PID ARGS\nu0_a123 10 com.example\n') + ('u0_a123 11 /x/libnode.so pi\n' if self.engine else '')).encode()
        parts = shlex.split(cmd)
        if parts[:4] == ['run-as', pkg, 'sh', '-c']:
            inner = parts[4]
            if '/storage/emulated/0/Android/data/' in inner:
                raise RuntimeError('emulated storage denied to run-as')
        else:
            assert parts[:2] == ['sh', '-c']
            inner = parts[2]
        if inner == 'id -u': return b'10123\n'
        if inner == 'cat /proc/10/cmdline':
            if self.cmdline_fail: raise RuntimeError('proc access denied')
            return b'/x/libnode.so\x00pi\x00' if self.full_engine else b'com.example\x00'
        if inner.startswith('if [ -e '):
            path = shlex.split(inner)[3]
            return b'EXISTS\n' if path in self.files or path in self.dirs or path in self.links else b'ABSENT\n'
        if inner.startswith('if [ -L '):
            path = shlex.split(inner)[3]
            return b'LINK\n' if path in self.links else b'REGULAR\n'
        if inner.startswith('for p in files '): return b'VERIFIED\n'
        if inner.startswith('readlink -f '): return (shlex.split(inner)[2] + '\n').encode()
        if inner.startswith('mkdir '):
            path = shlex.split(inner)[1]
            if path in self.dirs: raise RuntimeError('already exists')
            self.dirs.add(path); return b''
        if inner.startswith('umask 077; set -C; cat > '):
            path = shlex.split(inner)[-1]
            if path in self.files or path in self.links: raise RuntimeError('already exists')
            self.files[path] = data; return b''
        if inner.startswith('sha256sum '):
            path = shlex.split(inner)[1]
            if path not in self.files: raise RuntimeError('absent')
            return (m.sha(self.files[path]) + '  ' + path + '\n').encode()
        if inner.startswith('rm '):
            path = shlex.split(inner)[1]; del self.files[path]; return b''
        raise AssertionError('unexpected command: ' + inner)


checks = []
def check(name, fn):
    try:
        result = fn()
        if result is False: raise AssertionError('false')
        checks.append({'name': name, 'pass': True})
    except Exception as e:
        checks.append({'name': name, 'pass': False, 'error': repr(e)})

def rejects(fn):
    try: fn()
    except (ValueError, RuntimeError, FileExistsError): return True
    return False

base = Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
work = base / ('lead-ds2-test-' + uuid.uuid4().hex); work.mkdir()
fake = Fake()
binding = m.validate_device(fake, pkg, apk)
check('emulator_and_apk_binding', lambda: binding['uid'] == 10123)
check('physical_serial_rejected', lambda: rejects(lambda: m.check_inputs('actual-device', pkg, apk, workspace)))
check('release_package_rejected', lambda: rejects(lambda: m.check_inputs(fake.serial, 'com.example.release', apk, workspace)))
check('foreign_workspace_rejected', lambda: rejects(lambda: m.check_inputs(fake.serial, pkg, apk, workspace + '/..')))
fake.qemu = '0'; check('non_emulator_rejected', lambda: rejects(lambda: m.validate_device(fake, pkg, apk))); fake.qemu = '1'
fake.apk = 'c' * 64; check('apk_mismatch_rejected', lambda: rejects(lambda: m.validate_device(fake, pkg, apk))); fake.apk = apk
result = m.create_workspace(fake, pkg, workspace, apk, binding['uid'])
check('seven_files_and_owner_are_written_exactly', lambda: len(result['files']) == 7 and len(fake.files) == 8)
check('workspace_shell_channel_and_app_access_unverified', lambda: result['workspace_channel'] == 'adb-shell' and result['app_workspace_access'] == 'UNVERIFIED')
old = dict(fake.files)
check('existing_workspace_rejected_without_overwrite', lambda: rejects(lambda: m.create_workspace(fake, pkg, workspace, apk, binding['uid'])) and fake.files == old)
receipt = work / 'extension.json'
fake.engine = True
check('running_engine_rejects_install', lambda: rejects(lambda: m.install_extension(fake, pkg, 'matrix', receipt, binding)) and not receipt.exists())
fake.engine = False
fake.full_engine = True
check('truncated_ps_engine_rejected_by_proc', lambda: rejects(lambda: m.install_extension(fake, pkg, 'matrix', receipt, binding)) and not receipt.exists())
fake.full_engine = False; fake.cmdline_fail = True
check('unreadable_proc_rejected', lambda: rejects(lambda: m.install_extension(fake, pkg, 'matrix', receipt, binding)) and not receipt.exists())
fake.cmdline_fail = False
record = m.install_extension(fake, pkg, 'matrix', receipt, binding)
check('extension_matches_original_bytes', lambda: fake.files[record['target']] == (m.BASE / 'matrix-faux.ts').read_bytes())
fake.engine = True
check('running_engine_rejects_remove', lambda: rejects(lambda: m.remove_extension(fake, pkg, receipt, binding)) and record['target'] in fake.files)
fake.engine = False
good = fake.files[record['target']]; fake.files[record['target']] = b'changed'
check('changed_extension_not_removed', lambda: rejects(lambda: m.remove_extension(fake, pkg, receipt, binding)) and record['target'] in fake.files)
fake.files[record['target']] = good
fake.links.add(record['target'])
check('symlink_extension_not_removed', lambda: rejects(lambda: m.remove_extension(fake, pkg, receipt, binding)) and record['target'] in fake.files)
fake.links.clear()
check('only_owned_exact_extension_removed', lambda: m.remove_extension(fake, pkg, receipt, binding)['removed'] == record['target'] and record['target'] not in fake.files)
check('no_settings_or_auth_writes', lambda: all(not ('settings.json' in a[1] or 'auth.json' in a[1]) for a, _ in fake.calls if len(a) > 1))
def check_diagnostic():
    with patch.object(m.subprocess, 'run', return_value=CompletedProcess([], 1, b'limited-out', b'permission denied')):
        try: m.Adb('unused', 'emulator-5608').run('shell', 'sh -c readlink')
        except RuntimeError as e: return 'readlink' in str(e) and 'limited-out' in str(e) and 'permission denied' in str(e)
    return False
check('failed_command_keeps_bounded_output', check_diagnostic)
out = here.parent / 'checks/DEVICE-PREP-HOST-v3.json'
with out.open('x', encoding='utf-8') as f:
    json.dump({'classification': 'HOST SIMULATED; no ADB used', 'checks': checks}, f, indent=2); f.write('\n')
if work.resolve().parent != base: raise RuntimeError('bad cleanup root')
shutil.rmtree(work)
with (here.parent / 'checks/DEVICE-PREP-HOST-v3-CLEANUP.json').open('x', encoding='utf-8') as f:
    json.dump({'root': str(work), 'absent_after': not work.exists()}, f, indent=2); f.write('\n')
print(json.dumps({'checks': checks, 'out': str(out)}, indent=2))
raise SystemExit(0 if all(c['pass'] for c in checks) else 1)
