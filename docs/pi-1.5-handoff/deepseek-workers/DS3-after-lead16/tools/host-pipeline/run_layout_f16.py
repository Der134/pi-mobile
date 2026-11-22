import hashlib, json, os, subprocess, sys, tempfile, time
from pathlib import Path

DELIV = Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS3-after-lead16')
TMP = Path(r'C:\Users\12648\AppData\Local\Temp\pipocket-ds3-after-lead16-20261106T0236')
APP = TMP / 'repo' / 'app'
FLUTTER = r'F:\flutter-sdk\bin\flutter.bat'
SBB = Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\SOURCE-BEFORE-BUILD.json')
TAG = sys.argv[1] if len(sys.argv) > 1 else time.strftime('%Y%m%d-%H%M%S')
if len(sys.argv) > 2:
    WIRE = Path(sys.argv[2])
else:
    candidates = sorted(TMP.glob('ds3al16-large-secondrun-*/wire.raw.jsonl'))
    WIRE = candidates[0] if candidates else DELIV / 'evidence' / 'host-large-secondrun' / 'wire-frames.redacted.jsonl'
EVID = DELIV / 'evidence' / ('host-layout-' + TAG)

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

assert WIRE.is_file(), str(WIRE)
EVID.mkdir(parents=True, exist_ok=False)
sbb = json.loads(SBB.read_text(encoding='utf8'))
def tree_hash():
    return {row['path']: sha_file(TMP / 'repo' / row['path']) for row in sbb}
before = tree_hash()
WORK = Path(tempfile.mkdtemp(prefix='ds3al16-layout-' + TAG + '-', dir=str(TMP)))
template = (DELIV / 'tools' / 'host-pipeline' / 'layout_f16_test.template.dart').read_text(encoding='utf8')
test_file = WORK / 'layout_f16_test.dart'
test_file.write_text(template.replace('__APP_URI__', APP.as_uri()), encoding='utf8')
RESULT = EVID / 'LAYOUT-RESULT.json'
config = {'wire': str(WIRE), 'result': str(RESULT)}
write_json(WORK / 'layout-config.json', config)
env = {k: v for k, v in os.environ.items()
       if not any(s in k.upper() for s in ['API_KEY', 'TOKEN', 'SECRET', 'CREDENTIAL'])}
env['C3_LAYOUT_CONFIG'] = str(WORK / 'layout-config.json')
started = time.monotonic()
args = [FLUTTER, 'test', '--no-pub', str(test_file), '--reporter', 'expanded']
proc = subprocess.run(args, cwd=str(APP), env=env, capture_output=True, timeout=600)
elapsed = time.monotonic() - started
(EVID / 'layout.stdout').write_bytes(proc.stdout)
(EVID / 'layout.stderr').write_bytes(proc.stderr)
write_json(EVID / 'COMMAND.json', {'argv': args, 'cwd': str(APP), 'exit': proc.returncode, 'elapsedSeconds': elapsed})
write_json(EVID / 'layout-config.json', config)
ops({'at': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'kind': 'host-layout-semantics', 'argv': args,
     'cwd': str(APP), 'exit': proc.returncode, 'elapsedSeconds': round(elapsed, 3),
     'logs': [str(EVID / 'layout.stdout'), str(EVID / 'layout.stderr')], 'classification': 'LOCAL_HOST_WIDGET'})
after = tree_hash()
stability = {'filesChecked': len(before), 'beforeAfterMatch': before == after,
             'changed': [k for k in before if before[k] != after.get(k)]}
write_json(EVID / 'SOURCE-STABILITY.json', stability)
report = json.loads(RESULT.read_text(encoding='utf8')) if RESULT.is_file() else {}
checks = []
def check(name, ok, detail=None):
    checks.append({'check': name, 'ok': bool(ok), 'detail': detail})

cards = report.get('cards') or []
surfaces = report.get('surfaces') or []
check('flutter test process exited 0', proc.returncode == 0, {'exit': proc.returncode})
check('replayed more than 500 real large wire frames', (report.get('framesReplayed') or 0) > 500,
      {'frames': report.get('framesReplayed'), 'lines': report.get('wireLines')})
check('three tool cards reconstructed from real frames', len(cards) == 3, {'cardIds': [c.get('id') for c in cards]})
check('A card arguments >= 512000 after replay', any((c.get('args') or 0) >= 512000 for c in cards),
      [c.get('args') for c in cards])
check('each card holds its image', all(c.get('images') == 1 for c in cards), [c.get('images') for c in cards])
check('two surfaces rendered without pump exception or card overlap',
      len(surfaces) == 2 and all(s.get('pumpException') is None and s.get('cardOverlap') is False for s in surfaces),
      surfaces)
check('each surface has three product tool-card widgets and three image strips',
      all(s.get('toolCardWidgets') == 3 and s.get('imageStrips') == 3 for s in surfaces),
      [{'w': s.get('width'), 'cards': s.get('toolCardWidgets'), 'images': s.get('imageStrips')} for s in surfaces])
check('semantics nodes present on both surfaces', all((s.get('semanticsNodes') or 0) > 10 for s in surfaces),
      [s.get('semanticsNodes') for s in surfaces])
check('layout durations recorded', all((s.get('layoutMs') or 0) > 0 for s in surfaces),
      [s.get('layoutMs') for s in surfaces])
check('source stability', stability['beforeAfterMatch'])
# archive a redacted copy of the replayed wire next to the layout evidence (replay itself uses the raw
# fixture-only wire because EngineLog.redactLine unescapes \" before JSON detection and therefore is not
# byte-preserving for JSONL frames with escaped quotes).
redacted_wire = EVID / 'wire-frames.replayed.redacted.jsonl'
DART = r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe'
rp = subprocess.run([DART, '--packages=' + str(APP / '.dart_tool' / 'package_config.json'),
                     str(DELIV / 'tools' / 'host-pipeline' / 'redact_evidence.dart'),
                     'lines', str(WIRE), str(redacted_wire)], capture_output=True, timeout=300)
assert rp.returncode == 0, rp.stderr.decode('utf8', 'replace')[:1000]
summary = {
    'tag': TAG, 'workRoot': str(WORK),
    'inputWire': str(WIRE), 'inputWireSha256': sha_file(WIRE), 'inputWireBytes': WIRE.stat().st_size,
    'replayWireIsRawFixtureOnly': True,
    'replayWireCredentialEnvStrippedByLauncher': True,
    'redactedWire': str(redacted_wire.relative_to(EVID)), 'redactedWireSha256': sha_file(redacted_wire),
    'result': report, 'sourceStability': stability,
}
write_json(EVID / 'SUMMARY.json', summary)
write_json(EVID / 'CHECKS.json', checks)
all_ok = all(row['ok'] for row in checks)
print(json.dumps({'tag': TAG, 'evidence': str(EVID), 'exit': proc.returncode, 'allChecksPass': all_ok,
                  'checks': checks, 'surfaces': [{k: s.get(k) for k in ('width', 'height', 'layoutMs', 'toolCardWidgets', 'imageStrips', 'semanticsNodes', 'cardOverlap', 'pumpException')} for s in surfaces]},
                 ensure_ascii=False, indent=1))
sys.exit(0 if all_ok else 1)