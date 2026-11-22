#!/usr/bin/env python3
"""Prepare only a fresh emulator/debug-package probe workspace or owned extension.

All device operations are explicit CLI actions. This module has no import-time ADB I/O.
"""
import argparse
import hashlib
import json
import re
import shlex
import subprocess
import uuid
from pathlib import Path

BASE = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/ds6/fixture')
LATE = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/fixtures/mark-late.ts')
WORKSPACE_FILES = {
    'sample.ts': 'd68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6',
    'sample.initial.ts': 'd68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6',
    'tsconfig.json': '1228ecc4f7b38d9bbd2439b4c6cc51091df22c50f05ce8b4110a1fa53e178e89',
    'package.json': '43b3a294334f24447b81c88d82e0dc55a4efb98d66450a65f0a350bfb31cff62',
}
EXTENSIONS = {
    'matrix': (BASE / 'matrix-faux.ts', 'ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725'),
    'mark-late': (LATE, 'ab29ef72bc63670e1f64be48b5ac87b312ea64711c04f5faff4f9c49628f73cf'),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_inputs(serial, package, apk_sha, workspace):
    if not re.fullmatch(r'emulator-[0-9]{4,5}', serial):
        raise ValueError('serial must be explicit emulator-NNNN')
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+\.debug', package):
        raise ValueError('package must be an explicit .debug package')
    if not re.fullmatch(r'[a-f0-9]{64}', apk_sha):
        raise ValueError('APK SHA-256 must be 64 lowercase hex digits')
    prefix = '/storage/emulated/0/Android/data/' + package + '/files/'
    if not workspace.startswith(prefix) or not re.fullmatch(r'ds2-probe-[a-f0-9]{32}', workspace[len(prefix):]):
        raise ValueError('workspace must be this package external files/ds2-probe-<32 hex>')


class Adb:
    def __init__(self, executable, serial):
        self.executable, self.serial = executable, serial

    def run(self, *args, data=None):
        cp = subprocess.run([self.executable, '-s', self.serial, *args], input=data,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
        if cp.returncode:
            command = args[1] if len(args) > 1 and args[0] == 'shell' else args[0]
            if 'cat /proc/' in command:
                stdout, stderr = '<suppressed process data>', '<suppressed process data>'
            else:
                def clean(raw):
                    s = raw.decode('utf-8', 'replace')[-500:]
                    s = re.sub(r'(?i)bearer\s+\S+|sk-[A-Za-z0-9_-]+', '[redacted]', s)
                    return re.sub(r'(?i)(api[_-]?key|authorization|password|token)\s*[:=]\s*\S+', r'\1=[redacted]', s)
                stdout, stderr = clean(cp.stdout), clean(cp.stderr)
            raise RuntimeError('ADB exit %s; command=%r; stdout=%r; stderr=%r' % (cp.returncode, command, stdout, stderr))
        return cp.stdout

    def installed_apk_sha(self, path):
        if not re.fullmatch(r'/data/app/[A-Za-z0-9_./+~=-]+/base\.apk', path):
            raise ValueError('unexpected installed APK path')
        cp = subprocess.run([self.executable, '-s', self.serial, 'exec-out', 'cat', path],
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=180)
        if cp.returncode:
            raise RuntimeError('installed APK read failed: ' + cp.stderr.decode('utf-8', 'replace')[-800:])
        return sha(cp.stdout)


def remote(adb, command, data=None):
    return adb.run('shell', command, data=data).decode('utf-8', 'strict').strip()


def run_as(adb, pkg, command, data=None):
    return remote(adb, 'run-as ' + pkg + ' sh -c ' + shlex.quote(command), data=data)


def shell(adb, command, data=None):
    return remote(adb, 'sh -c ' + shlex.quote(command), data=data)


def validate_device(adb, pkg, expected_apk):
    if remote(adb, 'getprop ro.kernel.qemu') != '1':
        raise RuntimeError('target does not attest emulator')
    paths = remote(adb, 'pm path ' + pkg).splitlines()
    if len(paths) != 1 or not paths[0].startswith('package:'):
        raise RuntimeError('expected one installed base APK; split or missing APK rejected')
    actual = adb.installed_apk_sha(paths[0][8:])
    if actual != expected_apk:
        raise RuntimeError('installed APK SHA-256 mismatch')
    uid = run_as(adb, pkg, 'id -u')
    if not uid.isdecimal():
        raise RuntimeError('cannot confirm debug package UID')
    return {'apk_path': paths[0][8:], 'apk_sha256': actual, 'uid': int(uid)}


def uid_number(value):
    if value.isdecimal():
        return int(value)
    m = re.fullmatch(r'u(\d+)_a(\d+)', value)
    return int(m.group(1)) * 100000 + 10000 + int(m.group(2)) if m else None


def engine_must_be_stopped(adb, pkg, uid):
    rows = remote(adb, 'ps -A -o UID,PID,ARGS').splitlines()
    if not rows or not re.search(r'UID\s+PID\s+ARGS', rows[0]):
        raise RuntimeError('cannot inspect process table')
    for row in rows[1:]:
        cols = row.split(None, 2)
        if len(cols) != 3:
            raise RuntimeError('incomplete process table')
        owner, pid, args = cols
        if not pid.isdecimal():
            raise RuntimeError('invalid process table PID')
        numeric = uid_number(owner)
        if re.search(r'libnode\.so|(^|[/ ])node(?:\s|$)|cli\.js|pi-apk', args, re.I):
            if numeric is None or numeric == uid:
                raise RuntimeError('engine process present or owner ambiguous')
        if numeric == uid:
            # ps may truncate ARGS; read the actual process command line or fail closed.
            full = run_as(adb, pkg, 'cat /proc/' + pid + '/cmdline')
            if not full:
                raise RuntimeError('cannot inspect an app process command line')
            full = full.replace('\x00', ' ')
            if re.search(r'libnode\.so|(^|[/ ])node(?:\s|$)|cli\.js|pi-apk', full, re.I):
                raise RuntimeError('engine process present in full command line')


def remote_state_with(runner, path):
    result = runner('if [ -e {0} ] || [ -L {0} ]; then echo EXISTS; else echo ABSENT; fi'.format(shlex.quote(path)))
    if result not in ('EXISTS', 'ABSENT'):
        raise RuntimeError('cannot establish target presence')
    return result


def remote_state(adb, pkg, path):
    return remote_state_with(lambda cmd: run_as(adb, pkg, cmd), path)


def exclusive_write_with(runner, path, data):
    if remote_state_with(runner, path) != 'ABSENT':
        raise RuntimeError('refusing to overwrite: ' + path)
    runner('umask 077; set -C; cat > ' + shlex.quote(path), data=data)
    output = runner('sha256sum ' + shlex.quote(path)).split()
    if not output or output[0] != sha(data):
        raise RuntimeError('device readback hash mismatch: ' + path)


def exclusive_write(adb, pkg, path, data):
    exclusive_write_with(lambda cmd, data=None: run_as(adb, pkg, cmd, data=data), path, data)


def source_bytes(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise RuntimeError('source hash mismatch: ' + str(path))
    return raw


def verify_extension_directory(adb, pkg):
    cmd = ('for p in files files/pihome files/pihome/extensions; do '
           '[ ! -L "$p" ] && [ -d "$p" ] || exit 2; done; echo VERIFIED')
    if run_as(adb, pkg, cmd) != 'VERIFIED':
        raise RuntimeError('extensions directory cannot be verified')


def create_workspace(adb, pkg, workspace, apk_sha, uid):
    files = {name: source_bytes(BASE / name, h) for name, h in WORKSPACE_FILES.items()}
    run_id, nonce, series = uuid.uuid4().hex, uuid.uuid4().hex + uuid.uuid4().hex, uuid.uuid4().hex
    files.update({'run-id.txt': (run_id + '\n').encode(), 'run-nonce.txt': (nonce + '\n').encode(),
                  'series-id.txt': (series + '\n').encode()})
    marker = {'kind': 'ds2-probe', 'package': pkg, 'workspace': workspace, 'apk_sha256': apk_sha,
              'run_id': run_id, 'nonce_sha256': sha(nonce.encode()), 'series_id': series}
    runner = lambda cmd, data=None: shell(adb, cmd, data=data)
    if remote_state_with(runner, workspace) != 'ABSENT':
        raise RuntimeError('workspace already exists')
    parent, leaf = workspace.rsplit('/', 1)
    real_parent = runner('readlink -f ' + shlex.quote(parent))
    if not real_parent.startswith('/storage/') or not real_parent.endswith('/Android/data/' + pkg + '/files'):
        raise RuntimeError('unexpected external files parent realpath')
    runner('mkdir ' + shlex.quote(workspace))
    actual = runner('readlink -f ' + shlex.quote(workspace))
    if actual != real_parent + '/' + leaf:
        raise RuntimeError('workspace realpath mismatch')
    exclusive_write_with(runner, workspace + '/.ds2-owner.json', (json.dumps(marker, sort_keys=True) + '\n').encode())
    for name, data in files.items():
        exclusive_write_with(runner, workspace + '/' + name, data)
    return {'workspace': workspace, 'realpath': actual, 'owner': marker,
            'files': {name: sha(data) for name, data in files.items()}, 'uid': uid,
            'workspace_channel': 'adb-shell', 'app_workspace_access': 'UNVERIFIED'}


def install_extension(adb, pkg, variant, receipt, binding):
    raw = source_bytes(*EXTENSIONS[variant])
    engine_must_be_stopped(adb, pkg, binding['uid'])
    name = 'ds2-probe-' + uuid.uuid4().hex + '.ts'
    target = 'files/pihome/extensions/' + name
    verify_extension_directory(adb, pkg)
    record = {'package': pkg, 'serial': adb.serial, 'apk_sha256': binding['apk_sha256'],
              'target': target, 'sha256': sha(raw), 'fixture': variant}
    with Path(receipt).open('x', encoding='utf-8') as f:
        json.dump(record, f, indent=2); f.write('\n')
    exclusive_write(adb, pkg, target, raw)
    engine_must_be_stopped(adb, pkg, binding['uid'])
    return record


def remove_extension(adb, pkg, receipt, binding):
    record = json.loads(Path(receipt).read_text(encoding='utf-8'))
    if (record.get('package'), record.get('serial'), record.get('apk_sha256')) != (pkg, adb.serial, binding['apk_sha256']):
        raise RuntimeError('extension receipt identity mismatch')
    target = record.get('target', '')
    if not re.fullmatch(r'files/pihome/extensions/ds2-probe-[a-f0-9]{32}\.ts', target):
        raise ValueError('not an owned probe extension')
    if record.get('fixture') not in EXTENSIONS or record.get('sha256') != EXTENSIONS[record['fixture']][1]:
        raise RuntimeError('extension receipt has invalid fixture identity')
    engine_must_be_stopped(adb, pkg, binding['uid'])
    verify_extension_directory(adb, pkg)
    if run_as(adb, pkg, 'if [ -L {0} ]; then echo LINK; else echo REGULAR; fi'.format(shlex.quote(target))) != 'REGULAR':
        raise RuntimeError('extension path is a link; no deletion')
    got = run_as(adb, pkg, 'sha256sum ' + shlex.quote(target)).split()
    if not got or got[0] != record['sha256']:
        raise RuntimeError('extension changed or absent; no deletion')
    run_as(adb, pkg, 'rm ' + shlex.quote(target))
    if remote_state(adb, pkg, target) != 'ABSENT':
        raise RuntimeError('extension still present after deletion')
    engine_must_be_stopped(adb, pkg, binding['uid'])
    return {'removed': target, 'sha256_before': record['sha256']}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--adb', required=True); p.add_argument('--serial', required=True)
    p.add_argument('--package', required=True); p.add_argument('--apk-sha256', required=True)
    p.add_argument('--workspace', required=True)
    sub = p.add_subparsers(dest='action', required=True)
    prepare = sub.add_parser('workspace'); prepare.add_argument('--receipt', required=True)
    install = sub.add_parser('install-extension'); install.add_argument('--fixture', choices=sorted(EXTENSIONS), required=True); install.add_argument('--receipt', required=True)
    remove = sub.add_parser('remove-extension'); remove.add_argument('--receipt', required=True)
    args = p.parse_args()
    check_inputs(args.serial, args.package, args.apk_sha256, args.workspace)
    if args.action != 'remove-extension' and Path(args.receipt).exists():
        raise FileExistsError('receipt already exists')
    adb = Adb(args.adb, args.serial)
    binding = validate_device(adb, args.package, args.apk_sha256)
    if args.action == 'workspace':
        with Path(args.receipt).open('x', encoding='utf-8') as f:
            json.dump({'status': 'planned', 'package': args.package, 'serial': args.serial,
                       'workspace': args.workspace, 'apk_sha256': args.apk_sha256}, f, indent=2)
            f.write('\n')
        result = create_workspace(adb, args.package, args.workspace, args.apk_sha256, binding['uid'])
        with Path(args.receipt).open('w', encoding='utf-8') as f:
            json.dump(dict(result, status='complete'), f, indent=2); f.write('\n')
    elif args.action == 'install-extension':
        result = install_extension(adb, args.package, args.fixture, args.receipt, binding)
    else:
        result = remove_extension(adb, args.package, args.receipt, binding)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
