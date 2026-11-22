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
EVID = DELIV / 'evidence' / ('host-large-' + TAG)

def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def sha_text(t):
    return hashlib.sha256(t.encode('utf8')).hexdigest()

def write_json(p, obj):
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf8')

def ops(row):
    with open(DELIV / 'OPERATIONS.jsonl', 'a', encoding='utf8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')

# ---- preflight inputs ----
assert (TMP / 'repo').is_dir(), 'source extraction missing'
if not CLI.is_file():
    import tarfile
    eng = TMP / 'engine2'
    eng.mkdir(parents=True, exist_ok=True)
    with tarfile.open(APP / 'assets' / 'engine' / 'pi.tgz', 'r:gz') as t:
        t.extractall(eng)
    assert CLI.is_file(), 'engine extraction failed'
for p in [APP / 'lib' / 'engine_service.dart', APP / 'lib' / 'session_manager.dart', APP / 'lib' / 'chat_reducer.dart',
          APP / 'lib' / 'chat_page.dart', FIXTURE, PROBE, IMAGE, CLI, SBB]:
    assert p.is_file(), str(p)
EVID.mkdir(parents=True, exist_ok=False)
WORK = Path(tempfile.mkdtemp(prefix='ds3al16-large-' + TAG + '-', dir=str(TMP)))
SERVER_LOG = WORK / 'server-log'
RESULT = EVID / 'PIPELINE-RESULT.json'
RAW_WIRE = WORK / 'wire.raw.jsonl'
inputs = {
    'sourceArchiveSha256': '7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659',
    'enginePiTgzSha256': '0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505',
    'fixtureSha256': sha_file(FIXTURE), 'fixtureBytes': FIXTURE.stat().st_size,
    'probeExtensionSha256': sha_file(PROBE), 'probeBytes': PROBE.stat().st_size,
    'imageSha256': sha_file(IMAGE), 'imageBytes': IMAGE.stat().st_size,
    'cliSha256': sha_file(CLI), 'cliBytes': CLI.stat().st_size,
    'sourceFilesChecked': 0,
}
sbb = json.loads(SBB.read_text(encoding='utf8'))
def tree_hash():
    rows = {}
    for row in sbb:
        p = TMP / 'repo' / row['path']
        rows[row['path']] = sha_file(p)
    return rows
before = tree_hash()
inputs['sourceFilesChecked'] = len(before)
assert all((TMP / 'repo' / r['path']).stat().st_size == r['bytes'] for r in sbb), 'source size drift before run'

# ---- server ----
env = {k: v for k, v in os.environ.items()
       if not any(s in k.upper() for s in ['API_KEY', 'TOKEN', 'SECRET', 'CREDENTIAL'])}
server = subprocess.Popen([NODE, str(DELIV / 'tools' / 'host-pipeline' / 'safe_fixture_server_f16.mjs'),
                           str(FIXTURE), str(SERVER_LOG), str(WORK / 'server-report.json')],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
result = None
try:
    ready = json.loads(server.stdout.readline().decode('utf8'))
    assert ready.get('ready') is True, ready
    port = int(ready['port'])
    text = PROBE.read_text(encoding='utf8')
    assert text.count('127.0.0.1:18765') == 1, 'probe endpoint occurrence drift'
    extension = WORK / 'probe-c1-r2.ts'
    extension.write_text(text.replace('127.0.0.1:18765', '127.0.0.1:' + str(port)), encoding='utf8')
    template = (DELIV / 'tools' / 'host-pipeline' / 'pipeline_f16_test.template.dart').read_text(encoding='utf8')
    assert template.count('__APP_URI__') >= 3
    test_file = WORK / 'pipeline_f16_test.dart'
    test_file.write_text(template.replace('__APP_URI__', APP.as_uri()), encoding='utf8')
    config = {
        'node': NODE, 'cli': str(CLI), 'extension': str(extension), 'image': str(IMAGE),
        'support': str(WORK / 'support'), 'workspace': str(WORK / 'workspace'),
        'result': str(RESULT), 'rawWire': str(RAW_WIRE),
    }
    write_json(WORK / 'test-config.json', config)
    env['C3_PIPELINE_CONFIG'] = str(WORK / 'test-config.json')
    started = time.monotonic()
    args = [FLUTTER, 'test', '--no-pub', str(test_file), '--reporter', 'expanded']
    proc = subprocess.run(args, cwd=str(APP), env=env, capture_output=True, timeout=600)
    elapsed = time.monotonic() - started
    (EVID / 'pipeline.stdout').write_bytes(proc.stdout)
    (EVID / 'pipeline.stderr').write_bytes(proc.stderr)
    write_json(EVID / 'COMMAND.json', {'argv': args, 'cwd': str(APP), 'exit': proc.returncode,
                                       'elapsedSeconds': elapsed,
                                       'environment': {'C3_PIPELINE_CONFIG': 'test-config.json (WORK, see config copy)'}})
    write_json(EVID / 'test-config.json', config)
    ops({'at': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'kind': 'host-large-pipeline',
         'argv': args, 'cwd': str(APP), 'exit': proc.returncode, 'elapsedSeconds': round(elapsed, 3),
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
             'changed': [k for k in before if before[k] != after.get(k)],
             'note': 'app/.dart_tool was created by offline pub get before this run and is not part of the 622-file frozen source'}
write_json(EVID / 'SOURCE-STABILITY.json', stability)
assert stability['beforeAfterMatch'], 'source drifted during run'

metadata = json.loads((WORK / 'server-report.json').read_text(encoding='utf8'))
write_json(EVID / 'SERVER-METADATA.json', metadata)
# archive original fixture request/response payloads (fixture-only), then redact copies
redact_script = DELIV / 'tools' / 'host-pipeline' / 'redact_evidence.dart'
raw_dir = EVID / 'fixture-original'
raw_dir.mkdir(exist_ok=True)
redact_rows = []
for row in metadata['requests']:
    for key, dest in [('requestFile', 'request'), ('responseFile', 'response')]:
        src = SERVER_LOG / row[key]
        dst = raw_dir / (row['requestFile'] if dest == 'request' else row['responseFile'])
        shutil.copy2(src, dst)
        redact_rows.append({'path': str(dst.relative_to(EVID)), 'sha256': sha_file(dst),
                            'bytes': dst.stat().st_size, 'kind': dest})
assert len(metadata['requests']) == 2, metadata
assert [r['followup'] for r in metadata['requests']] == [False, True], metadata
assert all(r['c1ToolDeclared'] for r in metadata['requests']), metadata
assert metadata['requests'][0]['mode'] == 'large', metadata['requests']

# raw wire hash + product-code redaction
wire_sha = sha_file(RAW_WIRE) if RAW_WIRE.is_file() else None
red_wire = EVID / 'wire-frames.redacted.jsonl'
proc = subprocess.run([DART, '--packages=' + str(APP / '.dart_tool' / 'package_config.json'),
                       str(redact_script), 'lines', str(RAW_WIRE), str(red_wire)],
                      capture_output=True, timeout=300)
red_out = proc.stdout.decode('utf8', 'replace').strip()
if proc.returncode != 0:
    raise SystemExit('redaction failed: ' + proc.stderr.decode('utf8', 'replace')[:2000])
for row in redact_rows:
    src = EVID / row['path']
    dst = EVID / (row['path'] + '.redacted')
    rp = subprocess.run([DART, '--packages=' + str(APP / '.dart_tool' / 'package_config.json'),
                         str(redact_script), 'whole', str(src), str(dst)], capture_output=True, timeout=300)
    if rp.returncode != 0:
        raise SystemExit('redaction failed: ' + rp.stderr.decode('utf8', 'replace')[:2000])
    row['redacted'] = str(dst.relative_to(EVID))
    row['redactedSha256'] = sha_file(dst)

report = json.loads(RESULT.read_text(encoding='utf8'))
summary = {
    'tag': TAG,
    'workRoot': str(WORK),
    'inputs': inputs,
    'server': {'requests': [{k: r[k] for k in ('serial', 'mode', 'followup', 'requestBytes',
                                                'responseBytes', 'responseSha256', 'responseSseFrames',
                                                'responseEndsDone', 'hasToolCallsFinish', 'hasStopFinish',
                                                'c1ToolDeclared')} for r in metadata['requests']]},
    'reportHighlights': {k: report.get(k) for k in ('promptSuccess', 'settledReached', 'finalAssistantObserved',
                                                    'eventCounts', 'wire', 'stageTimingsMs', 'argsPipeline',
                                                    'imagePipeline', 'consumerErrors', 'runBarrier', 'runUnknown',
                                                    'lateAfterSettled', 'reduceMicros', 'maxReduceMicros')},
    'cards': report.get('cards'),
    'wireRawSha256': wire_sha,
    'wireRedactedFile': str(red_wire.relative_to(EVID)),
    'wireRedactedSha256': sha_file(red_wire) if red_wire.is_file() else None,
    'redaction': {'engineLogRedactLine': json.loads(red_out) if red_out else None,
                  'payloads': redact_rows},
    'sourceStability': stability['beforeAfterMatch'],
}
write_json(EVID / 'SUMMARY.json', summary)
checks = []
def check(name, ok, detail=None):
    checks.append({'check': name, 'ok': bool(ok), 'detail': detail})
    return ok
ok = True
ok &= check('prompt success', report.get('promptSuccess') is True)
ok &= check('settled reached', report.get('settledReached') is True)
ok &= check('final assistant text observed', report.get('finalAssistantObserved') is True)
ok &= check('three tool cards', len(report.get('cards') or []) == 3)
cards = report.get('cards') or []
ok &= check('each card has own FINAL only, no partial, image held',
            all(c['finalMarkerPresent'] and not c['otherFinalMarkersPresent']
                and not c['partialMarkerPresent'] and c['imageCount'] == 1 for c in cards))
ok &= check('card output equals same toolCallId tool_execution_end text',
            all(c['authoritativeToolOutputMatched'] for c in cards))
ok &= check('A card args >= 512000', any(c['argumentCharacters'] >= 512000 for c in cards),
            [c['argumentCharacters'] for c in cards])
ok &= check('consumer errors empty', report.get('consumerErrors') == [])
ok &= check('no late tool/message events after settled', report.get('lateAfterSettled', {}).get('toolOrMessageEvents') == 0)
ok &= check('runBarrier/runUnknown false', report.get('runBarrier') is False and report.get('runUnknown') is False)
ok &= check('wire frames >= 500', (report.get('wire') or {}).get('frames', 0) >= 500)
ok &= check('fixture requests large then followup with c1_multi declared',
            [r['followup'] for r in metadata['requests']] == [False, True] and all(r['c1ToolDeclared'] for r in metadata['requests']))
ok &= check('source stability', stability['beforeAfterMatch'])
write_json(EVID / 'CHECKS.json', checks)
print(json.dumps({'tag': TAG, 'evidence': str(EVID), 'allChecksPass': bool(ok),
                  'checks': checks, 'settledMs': report.get('stageTimingsMs', {}).get('agentSettled'),
                  'wireFrames': report.get('wire', {}).get('frames'),
                  'cards': [{'id': c['id'], 'args': c['argumentCharacters'], 'images': c['imageCount'],
                             'out': c['outputCharacters']} for c in cards]}, ensure_ascii=False, indent=1))
sys.exit(0 if ok else 1)