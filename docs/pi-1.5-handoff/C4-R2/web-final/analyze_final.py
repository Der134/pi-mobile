"""Read-only local evidence analysis. Does not open a VM, engine, or device."""
import hashlib
import json
import pathlib
import struct
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'web-final'
APK = 'a0ea70a13f3b89b46b3c163ef16b3493e3dd7a2eb658a9b3aca4cd5aebe0cab6'
SOURCE = 'fb2889dd533be2862c390bc0d09204fa88885686dbee30b84119a4f6a889ac14'
WEB = 'pihome/npm/node_modules/pi-web-access/dist/index.js'
CONFIG = OUT / 'REPLAY.json'
FROZEN = OUT / 'INPUTS.json'
rows = []
bound = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def note(name, observed=None, expected=None, missing=None):
    row = {'name': name, 'classification': 'UNKNOWN' if missing else 'FACT'}
    if missing:
        row.update({'result': 'UNKNOWN', 'evidenceNeeded': missing})
    else:
        row.update({'result': 'SATISFIED' if observed == expected else 'DIFFERENT',
                    'observed': observed, 'expected': expected})
    rows.append(row)


def take(name):
    if not name or not (ROOT / name).is_file():
        return None
    if name in bound:
        raw = (ROOT / bound[name]['snapshot']).read_bytes()
        assert sha(raw) == bound[name]['sha256'], name
        return raw
    raw = (ROOT / name).read_bytes()
    digest = sha(raw)
    snap = OUT / 'inputs' / (digest + '-' + pathlib.Path(name).name)
    snap.parent.mkdir(exist_ok=True)
    if not snap.exists():
        snap.write_bytes(raw)
    assert snap.read_bytes() == raw
    bound[name] = {'sha256': digest, 'bytes': len(raw), 'snapshot': snap.relative_to(ROOT).as_posix()}
    return raw


def parse(raw):
    return json.loads(raw.decode('utf-8-sig'))


def jsonlines(raw):
    return [json.loads(line) for line in raw.decode('utf-8-sig').splitlines()]


def strings(value):
    if isinstance(value, dict):
        for key in ['text', 'content-desc', 'hint']:
            if value.get(key):
                yield value[key]
        for child in value.values():
            yield from strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from strings(child)


if not CONFIG.exists():
    (OUT / 'PENDING.json').write_text(json.dumps({
        'classification': 'UNKNOWN', 'expectedApk': APK, 'expectedSource': SOURCE,
        'evidenceNeeded': 'Root must provide REPLAY.json actual paths and fresh tablet inputs; template is not actual evidence',
        'noDeviceCalls': True}, indent=2) + '\n', encoding='utf-8')
    print('UNKNOWN: REPLAY.json actual evidence map not supplied')
    sys.exit(2)
if FROZEN.exists():
    bound = json.loads(FROZEN.read_text(encoding='utf-8'))
config_raw = take('web-final/REPLAY.json')
config = parse(config_raw)
fixed_names = ['tablet/INSTALLED-LATEST-APK.json', 'hint-fix/APK-BINDING.json',
               'web-prep/closure/PAYLOAD-SHA256.json', 'web-device/device-sha256sums.txt']
fixed = {name: take(name) for name in fixed_names}
roles = ['session', 'webConfig', 'modelRoute', 'server', 'runtimeLog',
         'runtimeBinding', 'wholeClosureCheck', 'commandCache', 'appPid', 'tabletCommands']
raw = {role: take(config.get(role)) for role in roles}
core = ['session', 'webConfig', 'modelRoute', 'server', 'runtimeLog']
missing_core = [role for role in core if raw[role] is None]
if missing_core or any(value is None for value in fixed.values()):
    (OUT / 'PENDING.json').write_text(json.dumps({
        'classification': 'UNKNOWN', 'expectedApk': APK, 'expectedSource': SOURCE,
        'evidenceNeeded': missing_core + [name for name, value in fixed.items() if value is None],
        'noProductResultClaimed': True}, indent=2) + '\n', encoding='utf-8')
    print('UNKNOWN: actual core inputs missing: ' + ', '.join(missing_core))
    sys.exit(2)

installed = parse(fixed[fixed_names[0]])
delivery = parse(fixed[fixed_names[1]])
note('actual latest installed APK identity', installed['sha256'], APK)
note('latest installed source identity', installed['sourceArchiveSha256'], SOURCE)
note('delivery APK identity', delivery['sha256'], APK)
note('delivery source identity', delivery['sourceArchiveSha256'], SOURCE)
note('all four actual device reads', installed['fourDeliveryDeviceReads'], [APK] * 4)
# Large already-delivered artifacts are rehashed in place; they are not copied into snapshots.
artifacts = {}
for name, expected in [('hint-fix/candidate-source.zip', SOURCE),
                       ('hint-fix/pipocket-C4-R2-final-debug.apk', APK)]:
    path = ROOT / name
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    artifacts[name] = digest
    note('actual delivery artifact ' + name, digest, expected)
with zipfile.ZipFile(ROOT / 'hint-fix/candidate-source.zip') as archive:
    source_hint = archive.read('app/lib/local_commands.dart').decode('utf-8')
note('actual source uses browser curator description',
     '本地 curator 浏览器页面' in source_hint and '可能触发模型回复' in source_hint, True)

payload = parse(fixed[fixed_names[2]])
if raw['runtimeBinding'] is None:
    note('final engine fixture identity and cwd aliases',
         missing='actual final runtime-binding.json with package file hashes and cwd stat')
else:
    runtime = parse(raw['runtimeBinding'])
    files = runtime.get('files', {})
    note('final powerline runtime 34 file identities', len(files) == 34 and
         all(x.get('actualSha256') == x.get('expectedSha256') and x.get('equal') for x in files.values()), True)
    aliases = [line.split(',', 1)[0] for line in runtime.get('cwdStat', '').splitlines() if line.strip()]
    note('final actual cwd aliases', len(aliases) == 2 and aliases[0] == aliases[1], True)
if raw['wholeClosureCheck'] is None:
    note('final consumer complete deployed closure', missing='fresh final web-full-sha-check.stdout, not the old 673e output')
else:
    expected = {'files/' + key + ': OK' for key in payload}
    output = raw['wholeClosureCheck'].decode().splitlines()
    note('final consumer complete deployed closure', len(output) == 10677 and set(output) == expected, True)
if raw['commandCache'] is None or raw['appPid'] is None:
    note('final actual command sourceInfo.path', missing='final App read-only VM cache and immediately observed App PID')
else:
    cache = parse(raw['commandCache'])
    note('final actual cache PID', cache['vm']['pid'], int(raw['appPid'].decode().strip()))
    for key in ['sameVersion', 'sameNotifierHash', 'sameLength', 'sameContents']:
        note('final actual cache ' + key, cache['stability'][key], True)
    methods = sorted({j['frame']['method'] for j in cache['journal'] if j['direction'] == 'request'})
    note('VM methods only read objects', methods, ['getIsolate', 'getObject', 'getVM'])
    sources = {c['name']: c.get('sourceInfo', {}).get('path') for c in cache['commands']}
    for name in ['websearch', 'curator']:
        note('final command path ' + name, sources.get(name),
             '/data/user/0/com.pipocket.pipoc.debug/files/' + WEB)

model = parse(raw['modelRoute'])['providers']['openai']
note('controlled existing provider route', [model['api'], model['baseUrl']],
     ['openai-completions', 'http://127.0.0.1:18745/v1'])
note('web configuration workflow', parse(raw['webConfig'])['workflow'], 'none')
session = jsonlines(raw['session'])
server = jsonlines(raw['server'])
marker = config['marker']
starts = [i for i, value in enumerate(server) if value['kind'] == 'model-request' and
          any(m.get('role') == 'user' and marker in str(m.get('content'))
              for m in value['body']['messages']) and value['completedToolMessages'] == 0]
note('unique actual first request for fresh marker', len(starts), 1)
events = []
if len(starts) == 1:
    for line, value in enumerate(server[starts[0]:], starts[0] + 1):
        events.append((line, value))
        if sum(x['kind'] == 'model-response' for _, x in events) == 5:
            break
requests = [(line, x) for line, x in events if x['kind'] == 'model-request']
responses = [(line, x) for line, x in events if x['kind'] == 'model-response']
note('actual model requests in this fresh run', len(requests), 5)
note('actual model responses in this fresh run', len(responses), 5)
note('session actual marker', any(marker in str(x.get('message', {}).get('content'))
     for x in session if x.get('message', {}).get('role') == 'user'), True)
calls = [(line + 1, c) for line, x in enumerate(session)
         if x.get('message', {}).get('role') == 'assistant'
         for c in x['message']['content'] if c['type'] == 'toolCall']
results = {x['message']['toolCallId']: (line + 1, x['message'])
           for line, x in enumerate(session) if x.get('message', {}).get('role') == 'toolResult'}
note('actual final three tools', [c['name'] for _, c in calls], ['fetch_content', 'web_search', 'source_check'])
chains = []
for i, (line, call) in enumerate(calls):
    result_line, result = results[call['id']]
    text = '\n'.join(c['text'] for c in result['content'] if c['type'] == 'text')
    returned = [(n, m) for n, request in requests for m in request['body']['messages']
                if m.get('role') == 'tool' and m.get('tool_call_id') == call['id']]
    note(call['name'] + ' actual result no error', result['isError'], False)
    note(call['name'] + ' actual wire/session result exact', bool(returned) and
         all(m['content'] == text for _, m in returned), True)
    if i < len(responses):
        wire = responses[i][1]['chunks'][0]['choices'][0]['delta'].get('tool_calls', [])
        note(call['name'] + ' actual wire/session call exact', bool(wire) and
             [wire[0]['id'], wire[0]['function']['name'], json.loads(wire[0]['function']['arguments'])] ==
             [call['id'], call['name'], call['arguments']], True)
    chains.append({'call': call, 'sessionCallLine': line, 'sessionResultLine': result_line,
                   'serverResultLines': [n for n, _ in returned], 'textSha256': sha(text.encode()),
                   'details': result['details']})
if len(chains) == 3:
    note('actual extracted local text chars', chains[0]['details']['totalChars'], 220)
    note('actual controlled search results', chains[1]['details']['totalResults'], 1)
    artifact = chains[2]['details']['artifact']
    claim = artifact['claims'][0]
    note('actual source_check bounded assessment', [claim['status'], claim['confidence'],
         len(artifact['sources']), len(artifact['passages'])], ['unclear', 0.3, 1, 4])
custom = [x for x in session if x.get('type') == 'custom_message' and x.get('customType') == 'web-search-results']
if len(requests) == 5:
    user = requests[4][1]['body']['messages'][-1]
    note('fifth user equals actual custom results', any(x['content'] == user['content'] for x in custom), True)
    note('fifth actual custom has empty curator result',
         'No completed search results were available when the curator session finished.' in str(user), True)
log_lines = raw['runtimeLog'].decode('utf-8-sig').splitlines()
start_line = config.get('runtimeStartLine')
if not isinstance(start_line, int) or not 1 <= start_line <= len(log_lines):
    note('actual local curator browser auto-launch',
         missing='actual final-run log start line; old 673e errors cannot prove a final-run error')
else:
    log = '\n'.join(log_lines[start_line - 1:])
    note('actual local curator failed browser auto-launch', 'spawn xdg-open EACCES' in log, True)

ui = {}
for purpose, phase in config.get('phases', {}).items():
    if not phase:
        note('actual UI ' + purpose, missing='root actual phase prefix with PNG/layout/focus/dimension evidence')
        continue
    files = {suffix: take('tablet/' + phase + suffix) for suffix in
             ['.png', '.json', '-screen.json', '-focus.stdout', '-dimension.stdout']}
    if any(value is None for value in files.values()):
        note('actual UI ' + purpose, missing='all five real phase evidence files')
        continue
    meta = parse(files['-screen.json'])
    text = '\n'.join(strings(parse(files['.json'])))
    note(purpose + ' actual PNG hash', sha(files['.png']), meta['sha256'])
    note(purpose + ' actual dimensions', list(struct.unpack('>II', files['.png'][16:24])), [2136, 3200])
    note(purpose + ' capture foreground package', meta['package'], 'com.pipocket.pipoc.debug')
    if purpose == 'toolResult':
        note('actual final UI three successful cards', all('工具 ' + n + '，执行成功' in text
             for n in ['fetch_content', 'web_search', 'source_check']), True)
    elif purpose == 'sourceExpanded':
        note('actual final expanded unclear and passages', 'unclear (confidence 0.30)' in text and
             all('p-1-' + str(i) + ':' in text for i in range(4)), True)
    elif purpose == 'websearchHint':
        note('actual final corrected browser and model hint',
             '本地 curator 浏览器页面' in text and '可能触发模型回复' in text, True)
    ui[purpose] = {'phase': phase, 'pngSha256': sha(files['.png']), 'text': text,
                   'visualReview': 'UNKNOWN until worker separately views this PNG'}

if raw['tabletCommands'] is None:
    note('actual action safety sequence', missing='root tablet command journal and action prefixes')
else:
    journal = jsonlines(raw['tabletCommands'])
    for purpose, prefix in config.get('actions', {}).items():
        if not prefix:
            note('actual action ' + purpose, missing='root actual focus/dimension/dump/tap phase prefix')
            continue
        stages = {x['name']: x for x in journal if x.get('name', '').startswith(prefix + '-')}
        names = [prefix + '-' + suffix for suffix in ['focus', 'dimension', 'layout', 'tap']]
        note('actual action order ' + purpose, all(n in stages for n in names) and
             all(stages[n]['exit'] == 0 for n in names) and
             [stages[n]['at'] for n in names] == sorted(stages[n]['at'] for n in names), True)

report = {'classification': 'FACT', 'scope': 'Actual final APK only; 673e evidence remains frozen separately',
          'expectedApk': APK, 'expectedSource': SOURCE, 'artifacts': artifacts, 'inputs': bound,
          'sessionHeader': session[0], 'serverRunLines': events, 'toolChains': chains, 'ui': ui,
          'checks': rows, 'boundaries': [
              {'classification': 'FACT', 'text': 'Model requests are counted from actual controlled server traffic; mock usage=0 does not prove general slash workflows cost zero.'},
              {'classification': 'INFERENCE', 'text': 'Matching empty curator return and fifth request fit the fixed timeout/return path; absent explicit callback reason, timeout itself is not a FACT.'},
              {'classification': 'UNKNOWN', 'text': 'General Android browser GUI support, public/paid providers, native/PDF/video paths require separate actual evidence.'}]}
report['counts'] = {key: sum(x['result'] == key for x in rows) for key in ['SATISFIED', 'DIFFERENT', 'UNKNOWN']}
result_text = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
if report['counts']['UNKNOWN']:
    # An incomplete actual run can receive new evidence without changing old input snapshots.
    (OUT / ('ANALYSIS-partial-' + sha(result_text.encode()) + '.json')).write_text(result_text, encoding='utf-8')
else:
    FROZEN.write_text(json.dumps(bound, indent=2) + '\n', encoding='utf-8')
(OUT / 'ANALYSIS.json').write_text(result_text, encoding='utf-8')
print(json.dumps(report['counts']))
sys.exit(1 if report['counts']['DIFFERENT'] else 2 if report['counts']['UNKNOWN'] else 0)
