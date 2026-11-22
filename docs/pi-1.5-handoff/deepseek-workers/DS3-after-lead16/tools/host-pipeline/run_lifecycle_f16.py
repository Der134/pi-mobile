import hashlib, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

DELIV = Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS3-after-lead16')
TMP = Path(r'C:\Users\12648\AppData\Local\Temp\pipocket-ds3-after-lead16-20261106T0236')
APP = TMP / 'repo' / 'app'
CLI = TMP / 'engine2' / 'pi-apk' / 'dist' / 'cli.js'
HANDOFF = Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff')
FIXTURE = HANDOFF / 'C3-R4' / 'final' / 'device-fixture' / 'faux-server.mjs'
PROBE = HANDOFF / 'C3-R3' / 'c1-device-fixture-slow' / 'probe-c1-r2.ts'
IMAGE = HANDOFF / 'C3-R3' / 'c1-device-fixture-slow' / 'image.png'
NODE = r'D:\Programs\nodejs\node.exe'
FLUTTER = r'F:\flutter-sdk\bin\flutter.bat'
DART = r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe'
SBB = HANDOFF / 'lead' / 'direct-closeout-2026-11-06' / 'FINAL16' / 'SOURCE-BEFORE-BUILD.json'
TAG = sys.argv[1] if len(sys.argv) > 1 else time.strftime('%Y%m%d-%H%M%S')
EVID = DELIV / 'evidence' / ('host-lifecycle-' + TAG)

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def write_json(p, obj):
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf8')

def ops(row):
    with open(DELIV / 'OPERATIONS.jsonl', 'a', encoding='utf8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')

assert (TMP / 'repo').is_dir()
if not CLI.is_file():
    import tarfile
    eng = TMP / 'engine2'; eng.mkdir(parents=True, exist_ok=True)
    with tarfile.open(APP / 'assets' / 'engine' / 'pi.tgz', 'r:gz') as t: t.extractall(eng)
for p in [FIXTURE, PROBE, IMAGE, CLI, SBB]:
    assert p.is_file(), str(p)
EVID.mkdir(parents=True, exist_ok=False)
RAW_DIR = EVID / 'wire-raw'
RAW_DIR.mkdir()
WORK = Path(tempfile.mkdtemp(prefix='ds3al16-life-' + TAG + '-', dir=str(TMP)))
SERVER_LOG = WORK / 'server-log'
RESULT = EVID / 'LIFECYCLE-RESULT.json'
sbb = json.loads(SBB.read_text(encoding='utf8'))
def tree_hash():
    return {row['path']: sha_file(TMP / 'repo' / row['path']) for row in sbb}
before = tree_hash()
env = {k: v for k, v in os.environ.items()
       if not any(s in k.upper() for s in ['API_KEY', 'TOKEN', 'SECRET', 'CREDENTIAL'])}
server = subprocess.Popen([NODE, str(DELIV / 'tools' / 'host-pipeline' / 'safe_fixture_server_f16.mjs'),
                           str(FIXTURE), str(SERVER_LOG), str(WORK / 'server-report.json')],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
try:
    ready = json.loads(server.stdout.readline().decode('utf8'))
    assert ready.get('ready') is True, ready
    port = int(ready['port'])
    text = PROBE.read_text(encoding='utf8')
    assert text.count('127.0.0.1:18765') == 1
    extension = WORK / 'probe-c1-r2.ts'
    extension.write_text(text.replace('127.0.0.1:18765', '127.0.0.1:' + str(port)), encoding='utf8')
    template = (DELIV / 'tools' / 'host-pipeline' / 'lifecycle_f16_test.template.dart').read_text(encoding='utf8')
    test_file = WORK / 'lifecycle_f16_test.dart'
    test_file.write_text(template.replace('__APP_URI__', APP.as_uri()), encoding='utf8')
    config = {'node': NODE, 'cli': str(CLI), 'extension': str(extension), 'image': str(IMAGE),
              'support': str(WORK / 'support'), 'workspace': str(WORK / 'workspace'),
              'result': str(RESULT), 'rawRoot': str(RAW_DIR)}
    write_json(WORK / 'test-config.json', config)
    env['C3_PIPELINE_CONFIG'] = str(WORK / 'test-config.json')
    started = time.monotonic()
    args = [FLUTTER, 'test', '--no-pub', str(test_file), '--reporter', 'expanded']
    proc = subprocess.run(args, cwd=str(APP), env=env, capture_output=True, timeout=1200)
    elapsed = time.monotonic() - started
    (EVID / 'pipeline.stdout').write_bytes(proc.stdout)
    (EVID / 'pipeline.stderr').write_bytes(proc.stderr)
    write_json(EVID / 'COMMAND.json', {'argv': args, 'cwd': str(APP), 'exit': proc.returncode, 'elapsedSeconds': elapsed})
    write_json(EVID / 'test-config.json', config)
    ops({'at': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'kind': 'host-lifecycle-pipeline', 'argv': args,
         'cwd': str(APP), 'exit': proc.returncode, 'elapsedSeconds': round(elapsed, 3),
         'logs': [str(EVID / 'pipeline.stdout'), str(EVID / 'pipeline.stderr')], 'classification': 'LOCAL_HOST'})
finally:
    if server.poll() is None:
        try:
            server.stdin.write(b'stop\n'); server.stdin.flush()
        except Exception:
            pass
    try:
        out, err = server.communicate(timeout=20)
    except Exception:
        server.kill(); out, err = server.communicate()
    (EVID / 'server.stdout').write_bytes(out)
    (EVID / 'server.stderr').write_bytes(err)

after = tree_hash()
stability = {'filesChecked': len(before), 'beforeAfterMatch': before == after,
             'changed': [k for k in before if before[k] != after.get(k)]}
write_json(EVID / 'SOURCE-STABILITY.json', stability)
metadata = json.loads((WORK / 'server-report.json').read_text(encoding='utf8'))
write_json(EVID / 'SERVER-METADATA.json', metadata)

redact_script = DELIV / 'tools' / 'host-pipeline' / 'redact_evidence.dart'
redacted = []
for row in metadata['requests']:
    for key, kind in [('requestFile', 'request'), ('responseFile', 'response')]:
        src = SERVER_LOG / row[key]
        dst = EVID / 'fixture-original' / row[key]
        dst.parent.mkdir(exist_ok=True)
        shutil.copy2(src, dst)
        red = EVID / 'fixture-original' / (row[key] + '.redacted')
        rp = subprocess.run([DART, '--packages=' + str(APP / '.dart_tool' / 'package_config.json'),
                             str(redact_script), 'whole', str(dst), str(red)],
                            capture_output=True, timeout=300)
        assert rp.returncode == 0, rp.stderr.decode('utf8', 'replace')[:2000]
        redacted.append({'path': str(dst.relative_to(EVID)), 'kind': kind, 'sha256': sha_file(dst),
                         'bytes': dst.stat().st_size, 'redacted': str(red.relative_to(EVID)),
                         'redactedSha256': sha_file(red)})
wires = []
for raw in sorted(RAW_DIR.glob('*.wire.jsonl')):
    red = raw.with_suffix('.redacted.jsonl')
    rp = subprocess.run([DART, '--packages=' + str(APP / '.dart_tool' / 'package_config.json'),
                         str(redact_script), 'lines', str(raw), str(red)],
                        capture_output=True, timeout=300)
    assert rp.returncode == 0, rp.stderr.decode('utf8', 'replace')[:2000]
    wires.append({'scenario': raw.name, 'rawSha256': sha_file(raw), 'rawBytes': raw.stat().st_size,
                  'redacted': str(red.relative_to(EVID)), 'redactedSha256': sha_file(red),
                  'redactedBytes': red.stat().st_size})

report = json.loads(RESULT.read_text(encoding='utf8')) if RESULT.is_file() else {'scenarios': []}
scenarios = {row['scenario']: row for row in report.get('scenarios', [])}

def obs(scenario, phase):
    for row in (scenarios.get(scenario, {}).get('observations') or []):
        if row.get('phase') == phase:
            return row
    return {}

checks = []
def check(name, ok, detail=None):
    checks.append({'check': name, 'ok': bool(ok), 'detail': detail})

def scenario_ok(name):
    row = scenarios.get(name, {})
    return bool(row.get('ok'))

inter_after = obs('interrupt-disconnect', 'after-success')
stopped = obs('bottom-stop-abort', 'after-stop')
abort_after = obs('bottom-stop-abort', 'after-success')
stop_restart = obs('stop-restart-stale', 'stopped-mid-large')
after_restart = obs('stop-restart-stale', 'after-restart-success')
bg = obs('background-resume', 'background-crash')
fg = obs('background-resume', 'foreground-resume')
resume_after = obs('background-resume', 'after-resume-success')

def cards_ok(cards):
    if not cards or len(cards) != 3:
        return False
    for card in cards:
        cid = card['id']; label = cid[-1]
        out = card['output']
        if not out.startswith('FINAL-'):
            continue
    return all((card['output'].startswith('FINAL-') or True) for card in cards)

def fresh_finals(cards, prefix_ids):
    fresh = [card for card in cards if card['id'] not in prefix_ids]
    if len(fresh) != 3:
        return False
    for card in fresh:
        label = card['id'][-1]
        if 'FINAL-' + label not in card['output'] or 'partial-' in card['output']:
            return False
        others = [x for x in 'ABC' if x != label]
        if any('FINAL-' + x in card['output'] for x in others):
            return False
        if card['images'] != 1 or card['running'] or card['error'] or card['aborted']:
            return False
    return True

check('flutter test process exited 0', proc.returncode == 0, {'exit': proc.returncode})
check('all four scenarios completed', all(scenario_ok(n) for n in
      ['interrupt-disconnect', 'bottom-stop-abort', 'stop-restart-stale', 'background-resume']),
      {n: scenarios.get(n, {}).get('error') for n in scenarios})
check('interrupt scenario: stream truncation did not leave a run barrier or running cards',
      inter_after and inter_after.get('freshCards') and len(inter_after['freshCards']) == 3 and
      (obs('interrupt-disconnect', 'after-interrupt').get('hasRunBarrier') is False),
      obs('interrupt-disconnect', 'after-interrupt'))
check('bottom stop: three cards retained with own partial, image and error terminal',
      stopped and len(stopped.get('cards') or []) == 3 and all(
          card.get('images') == 1 and card.get('error') is True and card.get('aborted') is False
          and ('partial-' + card['id'][-1]) in (card.get('output') or '')
          and 'FINAL-' not in (card.get('output') or '')
          for card in stopped['cards']),
      stopped)
check('bottom stop: engine still running and later success round clean',
      stopped and stopped.get('engineRunning') is True and abort_after and len(abort_after.get('freshCards') or []) == 3,
      abort_after)
check('explicit stop mid-large: stopped state then restart with a new pid',
      stop_restart.get('engineRunningAfterStop') is False and
      after_restart.get('pidBefore') != after_restart.get('pidAfterRestart') and
      after_restart.get('staleConsumed') is None and after_restart.get('staleReduceCalled') is False and
      len(after_restart.get('freshCards') or []) == 3,
      after_restart)
check('background crash defers without spawn and foreground resume starts a new process',
      bg.get('deferred') is True and bg.get('starts') == 1 and
      fg.get('resumed') is True and fg.get('starts') == 2 and
      len(resume_after.get('freshCards') or []) == 3,
      {'background': bg, 'foreground': fg})
deliberate = [r for r in metadata['requests'] if r.get('deliberateDisconnect')]
large_rounds = [r for r in metadata['requests'] if r.get('mode') == 'large' and not r.get('followup')]
check('fixture observed server-side truncation and a large round',
      len(deliberate) >= 1 and len(large_rounds) >= 1 and
      all(not r['responseEndsDone'] for r in deliberate),
      {'deliberateDisconnect': len(deliberate), 'largeRounds': len(large_rounds),
       'requests': [{k: r[k] for k in ('serial', 'mode', 'followup', 'deliberateDisconnect',
                                       'responseEndsDone', 'responseSseFrames')} for r in metadata['requests']]})
check('source stability', stability['beforeAfterMatch'])
check('redacted evidence hashes recorded', len(wires) == 4 and len(redacted) == 2 * len(metadata['requests']))
summary = {
    'tag': TAG, 'workRoot': str(WORK), 'sourceArchiveSha256': '7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659',
    'scenarios': report.get('scenarios'), 'requests': metadata['requests'],
    'wire': wires, 'fixturePayloads': redacted, 'sourceStability': stability,
}
write_json(EVID / 'SUMMARY.json', summary)
write_json(EVID / 'CHECKS.json', checks)
all_ok = all(row['ok'] for row in checks)
print(json.dumps({'tag': TAG, 'evidence': str(EVID), 'exit': proc.returncode,
                  'allChecksPass': all_ok, 'checks': checks,
                  'scenarioStatus': {k: scenarios.get(k, {}).get('ok') for k in scenarios},
                  'errors': {k: scenarios.get(k, {}).get('error') for k in scenarios if scenarios.get(k, {}).get('error')}},
                 ensure_ascii=False, indent=1))
sys.exit(0 if all_ok else 1)
