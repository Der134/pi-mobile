"""Real-platform-only runner for the unchanged R4 guards. Standard-library only."""
import hashlib, json, os, pathlib, platform, signal, subprocess, sys, time

kind, node_arg, candidate_arg, output_arg = sys.argv[1:]
assert kind in ('arm32', 'arm32-rg', 'macos')
arm = kind.startswith('arm32')
assert (kind == 'macos' and sys.platform == 'darwin') or (arm and sys.platform in ('linux', 'android') and platform.machine().lower().startswith(('armv7', 'armv6'))), 'requires the actual target platform'
node, candidate, out = pathlib.Path(node_arg).resolve(), pathlib.Path(candidate_arg).resolve(), pathlib.Path(output_arg).resolve()
identity = json.loads(subprocess.check_output([str(node), '-p', 'JSON.stringify({version:process.version,platform:process.platform,arch:process.arch})'], text=True))
assert identity['version'] == 'v22.19.0', 'use the pinned Node v22.19.0'
assert (arm and identity['arch'] == 'arm' and identity['platform'] in ('linux', 'android')) or (kind == 'macos' and identity['platform'] == 'darwin')
packet = pathlib.Path(__file__).resolve().parent
for member in json.loads((packet / 'fixed-pi-members.json').read_text()):
    path = candidate / pathlib.PurePosixPath(member['path']).relative_to('pi-apk')
    assert hashlib.sha256(path.read_bytes()).hexdigest() == member['sha256'], str(path)
out.mkdir(exist_ok=False)
script = packet / ('rerun-' + kind + '.mjs')
command = [str(node), str(script), str(candidate), str(out / 'guard')]
record = {'command': command, 'node': identity, 'uname': list(os.uname()), 'outerSeconds': 60, 'startUnix': time.time(), 'snapshots': [], 'timeout': False}
known = set()
groups = set()
with (out / 'stdout').open('wb') as stdout, (out / 'stderr').open('wb') as stderr:
    proc = subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True)
    known.add(proc.pid)
    record['pid'] = proc.pid
    while proc.poll() is None and time.time() - record['startUnix'] < 60:
        lines = subprocess.check_output(['ps', '-axo', 'pid=,ppid=,pgid=,stat=,comm='], text=True).splitlines()
        rows = []
        for line in lines:
            fields = line.strip().split(None, 4)
            if len(fields) == 5:
                rows.append({'pid': int(fields[0]), 'ppid': int(fields[1]), 'pgid': int(fields[2]), 'state': fields[3], 'command': fields[4]})
        while True:
            expanded = known | {x['pid'] for x in rows if x['ppid'] in known}
            if expanded == known:
                break
            known = expanded
        own = [x for x in rows if x['pid'] in known]
        groups |= {x['pgid'] for x in own}
        record['snapshots'].append({'unix': time.time(), 'processes': own})
        time.sleep(.1)
    if proc.poll() is None:
        record['timeout'] = True
        for group in groups:
            if group != os.getpgrp():
                try:
                    os.killpg(group, signal.SIGKILL)
                except ProcessLookupError:
                    pass
    record['exit'] = proc.wait()
record['endUnix'] = time.time()
result_path = out / 'guard' / ('arm32.json' if arm else 'macos.json')
record['guardResult'] = json.loads(result_path.read_text()) if result_path.exists() else None
record['after'] = []
for line in subprocess.check_output(['ps', '-axo', 'pid=,ppid=,pgid=,stat=,comm='], text=True).splitlines():
    fields = line.strip().split(None, 4)
    if len(fields) == 5 and (int(fields[0]) in known or int(fields[2]) in groups):
        record['after'].append(line.strip())
result = record['guardResult']
record['accepted'] = record['exit'] == 0 and not record['timeout'] and result is not None and not record['after']
if kind == 'macos' and result:
    record['accepted'] &= not result['sentinelExists'] and bool(result['before'].strip()) and not result['after'].strip()
if arm and result:
    warnings = result['warnings']
    record['accepted'] &= result['requests'] == [] and any(x.get('type') == 'warning' and ('package manager' in x.get('message', '') or 'pkg install' in x.get('message', '')) for x in warnings)
(out / 'run.json').write_text(json.dumps(record, indent=2))
print(json.dumps({'accepted': record['accepted'], 'result': str(out / 'run.json')}))
sys.exit(0 if record['accepted'] else 1)
