"""Offline audit of the actual tablet prefix on APK 673e; never invokes a device."""
import hashlib
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'web-device'
INPUTS = OUT / 'ANALYSIS-INPUTS.json'
APK = '673e72061ef92d4b983bf95227bb5f25a1fa0f54e336ea0ad668d6afca638008'
WEB = 'pihome/npm/node_modules/pi-web-access/dist/index.js'
FILES = [
    'tablet/INSTALLED-FINAL-APK.json', 'consumer-fix/APK-BINDING.json',
    'tablet/commands.jsonl', 'web-device/commands.jsonl',
    'web-device/commands-objects-v2.json', 'web-device/commands-objects-v2-read.stdout',
    'web-device/commands-objects-v2-pid.stdout',
    'web-device/DEPLOYED.json', 'web-device/device-sha256sums.txt',
    'web-device/web-manifest-read.stdout', 'web-device/web-full-sha-check.stdout',
    'web-device/session-actual.jsonl', 'web-device/server/requests.jsonl',
    'web-device/session-after-commands.actual.jsonl', 'web-device/web-config-after-commands.actual.json',
    'tablet/engine-web-provider-build.log', 'tablet/RUNTIME-BINDING-web-provider-build.json',
    'tablet/models-web-route.actual.json', 'tablet/188-web-run-route.stdout',
    'tablet/188-web-run-reverse.stdout', 'web-prep/closure/BUILD.json',
    'web-prep/closure/PAYLOAD-SHA256.json', 'web-prep/closure/fixed-index.js',
    'web-prep/controlled_server.py', 'web-prep/web-search.json',
    'runtime/read-vm-objects.cjs',
]
for phase in ['188-web-run', '189-web-result', '191-send-curator',
              '194-send-websearch', '195-websearch-hint', '196-expand-source',
              '197-source-status-visible']:
    FILES.extend(f'tablet/{phase}{suffix}' for suffix in
                 ['.json', '-focus.stdout', '-dimension.stdout'])
for phase in ['189-web-result', '195-websearch-hint', '197-source-status-visible']:
    FILES.extend(f'tablet/{phase}{suffix}' for suffix in ['.png', '-screen.json'])


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


saved = json.loads(INPUTS.read_text(encoding='utf-8')) if INPUTS.exists() else {}
changed = False
for name in FILES:
    if name not in saved:
        raw = (ROOT / name).read_bytes()
        digest = sha(raw)
        snap = OUT / 'ANALYSIS-inputs' / f'{digest}-{pathlib.Path(name).name}'
        snap.parent.mkdir(exist_ok=True)
        if not snap.exists():
            snap.write_bytes(raw)
        assert snap.read_bytes() == raw
        saved[name] = {'sha256': digest, 'bytes': len(raw),
                       'snapshot': snap.relative_to(ROOT).as_posix()}
        changed = True
if changed:
    INPUTS.write_text(json.dumps(saved, indent=2) + '\n', encoding='utf-8')
BOUND = json.loads(INPUTS.read_text(encoding='utf-8'))


def data(name):
    spec = BOUND[name]
    raw = (ROOT / spec['snapshot']).read_bytes()
    assert sha(raw) == spec['sha256'], name
    return raw


def obj(name):
    return json.loads(data(name).decode('utf-8-sig'))


def lines(name):
    return [json.loads(line) for line in data(name).decode('utf-8-sig').splitlines()]


def texts(value):
    if isinstance(value, dict):
        for key in ['text', 'content-desc', 'hint']:
            if value.get(key):
                yield value[key]
        for child in value.values():
            yield from texts(child)
    elif isinstance(value, list):
        for child in value:
            yield from texts(child)


checks = []


def check(name, observed, expected=True):
    same = observed == expected
    if isinstance(observed, bytes):
        observed = {'sha256': sha(observed), 'bytes': len(observed)}
    if isinstance(expected, bytes):
        expected = {'sha256': sha(expected), 'bytes': len(expected)}
    checks.append({'classification': 'FACT', 'name': name, 'observed': observed,
                   'expected': expected, 'satisfied': same})


installed = obj('tablet/INSTALLED-FINAL-APK.json')
build = obj('web-prep/closure/BUILD.json')
deployed = obj('web-device/DEPLOYED.json')
payload = obj('web-prep/closure/PAYLOAD-SHA256.json')
check('this prefix installed APK only', installed['sha256'], APK)
check('source matches APK binding', installed['sourceArchiveSha256'],
      obj('consumer-fix/APK-BINDING.json')['sourceArchiveSha256'])
check('all four device reads match APK', installed['fourDeliveryDeviceReads'], [APK] * 4)
check('closure archive identity', deployed['archiveSha256'], build['tarSha256'])
check('declared deployed file count', deployed['verifiedFiles'], 10677)
manifest = data('web-device/device-sha256sums.txt')
check('actual copied manifest exact bytes', data('web-device/web-manifest-read.stdout'), manifest)
manifest_rows = {line.split('  ', 1)[1]: line.split('  ', 1)[0]
                 for line in manifest.decode().splitlines()}
expected_rows = {'files/' + key: value['sha256'] for key, value in payload.items()}
check('all manifest rows equal closure payload', manifest_rows == expected_rows)
sha_rows = data('web-device/web-full-sha-check.stdout').decode().splitlines()
check('all deployed files returned OK', len(sha_rows) == 10677 and
      set(sha_rows) == {key + ': OK' for key in expected_rows})
check('fixed web dist bytes', sha(data('web-prep/closure/fixed-index.js')), payload[WEB]['sha256'])
device_commands = lines('web-device/commands.jsonl')
check('actual whole closure sha256sum command exit',
      [x['exit'] for x in device_commands if x.get('name') == 'web-full-sha-check'], [0])

vm = obj('web-device/commands-objects-v2.json')
requests = [j['frame'] for j in vm['journal'] if j['direction'] == 'request']
check('VM reader only permitted read methods', sorted(set(x['method'] for x in requests)),
      ['getIsolate', 'getObject', 'getVM'])
check('actual VM request count', len(requests), 74)
check('VM PID matches immediately observed App PID', vm['vm']['pid'], vm['expectedAppPid'])
check('VM PID matches raw App pidof output', vm['vm']['pid'],
      int(data('web-device/commands-objects-v2-pid.stdout').decode().strip()))
for name in ['sameVersion', 'sameNotifierHash', 'sameLength', 'sameContents']:
    check('VM stability ' + name, vm['stability'][name])
command_paths = {x['name']: x.get('sourceInfo', {}).get('path') for x in vm['commands']}
for name in ['websearch', 'curator']:
    check('actual cache sourceInfo.path ' + name, command_paths[name],
          '/data/user/0/com.pipocket.pipoc.debug/files/' + WEB)

route = obj('tablet/models-web-route.actual.json')
check('route read immediately before send exact bytes',
      data('tablet/188-web-run-route.stdout'), data('tablet/models-web-route.actual.json'))
provider = route['providers']['openai']
check('existing provider API', provider['api'], 'openai-completions')
check('controlled existing provider URL', provider['baseUrl'], 'http://127.0.0.1:18745/v1')
check('ADB reverse actual loopback mapping',
      'tcp:18745 tcp:18745' in data('tablet/188-web-run-reverse.stdout').decode())

session = lines('web-device/session-actual.jsonl')
server = lines('web-device/server/requests.jsonl')
messages = [(i + 1, x['message']) for i, x in enumerate(session) if x['type'] == 'message']
calls = [(line, c) for line, m in messages if m['role'] == 'assistant'
         for c in m['content'] if c['type'] == 'toolCall']
results = {m['toolCallId']: (line, m) for line, m in messages if m['role'] == 'toolResult'}
model_requests = [(i + 1, x) for i, x in enumerate(server) if x['kind'] == 'model-request']
model_responses = [(i + 1, x) for i, x in enumerate(server) if x['kind'] == 'model-response']
check('actual model requests includes slash follow-on', len(model_requests), 5)
check('controlled provider model on all actual requests',
      {x['body']['model'] for _, x in model_requests} == {'probe-c4-r2-model'})
check('three actual tool calls in captured session', [c['name'] for _, c in calls],
      ['fetch_content', 'web_search', 'source_check'])
chains = []
for i, (session_line, call) in enumerate(calls):
    server_line, response = model_responses[i]
    wire = response['chunks'][0]['choices'][0]['delta']['tool_calls'][0]
    check(call['name'] + ' server call equals session call',
          (wire['id'], wire['function']['name'], json.loads(wire['function']['arguments'])) ==
          (call['id'], call['name'], call['arguments']))
    result_line, result = results[call['id']]
    result_text = '\n'.join(c['text'] for c in result['content'] if c['type'] == 'text')
    returns = [(line, m) for line, request in model_requests
               for m in request['body']['messages']
               if m.get('role') == 'tool' and m.get('tool_call_id') == call['id']]
    check(call['name'] + ' result preserved in next requests',
          bool(returns) and all(m['content'] == result_text for _, m in returns))
    check(call['name'] + ' actual result non-error', result['isError'], False)
    chains.append({'name': call['name'], 'id': call['id'], 'arguments': call['arguments'],
                   'sessionCallLine': session_line, 'sessionResultLine': result_line,
                   'serverResponseLine': server_line, 'serverResultRequestLines': [n for n, _ in returns],
                   'resultTextSha256': sha(result_text.encode()), 'details': result['details']})
check('fetch actual extracted length', chains[0]['details']['totalChars'], 220)
check('web_search actual one result', chains[1]['details']['totalResults'], 1)
check('source_check actual four passages', chains[2]['details']['passageCount'], 4)
claim = chains[2]['details']['artifact']['claims'][0]
check('source_check does not assert semantic verification',
      (claim['status'], claim['confidence']), ('unclear', 0.3))
fifth_line, fifth = model_requests[4]
last_user = fifth['body']['messages'][-1]
check('fifth request carries empty curator result', last_user['role'] == 'user' and
      'No completed search results were available when the curator session finished.' in
      last_user['content'][0]['text'] and 'Sources\n- None' in last_user['content'][0]['text'])
full_session = lines('web-device/session-after-commands.actual.jsonl')
check('subsequent immutable session preserves initial prefix', full_session[:len(session)], session)
custom_config = [x for x in full_session if x.get('customType') == 'curator-config']
check('actual curator-off custom message', len(custom_config) == 1 and
      custom_config[0]['details']['workflow'] == 'none' and
      custom_config[0]['content'][0]['text'] == 'Curator disabled — web_search will return raw results')
custom_results = [(i + 1, x) for i, x in enumerate(full_session)
                  if x['type'] == 'custom_message' and x.get('customType') == 'web-search-results']
check('fifth request body equals actual session custom message',
      len(custom_results) == 1 and last_user['content'] == custom_results[0][1]['content'])
check('actual slash result records zero queries and results',
      custom_results[0][1]['details']['queryCount'] == 0 and
      custom_results[0][1]['details']['totalResults'] == 0)
check('web config after commands retains workflow none',
      obj('web-device/web-config-after-commands.actual.json')['workflow'], 'none')
check('fifth model completion equals subsequent session assistant response',
      full_session[-1]['message']['content'][0]['text'],
      model_responses[-1][1]['chunks'][0]['choices'][0]['delta']['content'])
http_gets = [(i + 1, x) for i, x in enumerate(server) if x['kind'] == 'http-get']
check('controlled HTTP gets only first tool chain',
      [x['path'] for _, x in http_gets], ['/article', '/search', '/search', '/article'])

ui = {}
for phase in ['189-web-result', '195-websearch-hint', '197-source-status-visible']:
    text = list(texts(obj(f'tablet/{phase}.json')))
    png = data(f'tablet/{phase}.png')
    meta = obj(f'tablet/{phase}-screen.json')
    size = list(struct.unpack('>II', png[16:24]))
    check(phase + ' actual PNG matches capture metadata', sha(png), meta['sha256'])
    check(phase + ' actual PNG dimensions', size, [2136, 3200])
    check(phase + ' capture package', meta['package'], 'com.pipocket.pipoc.debug')
    ui[phase] = {'pngSha256': sha(png), 'dimensions': size, 'texts': text}
card_text = '\n'.join(ui['189-web-result']['texts'])
check('actual initial UI displays three successful tool cards',
      all('工具 ' + name + '，执行成功' in card_text for name in ['fetch_content', 'web_search', 'source_check']))
expanded = '\n'.join(ui['197-source-status-visible']['texts'])
check('expanded UI preserves status and four passages',
      'unclear (confidence 0.30)' in expanded and all('p-1-' + str(i) + ':' in expanded for i in range(4)))
hint = '\n'.join(ui['195-websearch-hint']['texts'])
check('actual hint also exists in semantic content',
      'Android 降级提示' in hint and '命令仍会转发给引擎' in hint)
commands = lines('tablet/commands.jsonl')
actions = {}
for prefix in ['188-web-run', '191-send-curator', '194-send-websearch', '196-expand-source']:
    stages = {x['name']: x for x in commands if x.get('name', '').startswith(prefix + '-')}
    names = [prefix + '-' + suffix for suffix in ['focus', 'dimension', 'layout', 'tap']]
    check(prefix + ' focus/dimension/dump precede tap', all(n in stages for n in names) and
          all(stages[n]['exit'] == 0 for n in names) and
          [stages[n]['at'] for n in names] == sorted(stages[n]['at'] for n in names))
    focus = data(f'tablet/{prefix}-focus.stdout').decode()
    check(prefix + ' foreground target App',
          any('mCurrentFocus' in line and 'com.pipocket.pipoc.debug' in line for line in focus.splitlines()))
    gate = data(f'tablet/{prefix}-dimension.stdout')
    check(prefix + ' dimension gate PNG', list(struct.unpack('>II', gate[16:24])), [2136, 3200])
    actions[prefix] = stages[prefix + '-tap']['at']
check('fifth model request after websearch action', fifth['at'] > actions['194-send-websearch'])
check('no new model request between curator-off and websearch',
      not any(actions['191-send-curator'] < x['at'] < actions['194-send-websearch'] for _, x in model_requests))
log = data('tablet/engine-web-provider-build.log').decode('utf-8-sig')
check('engine actual browser launcher failure retained', 'spawn xdg-open EACCES' in log)
check('engine actual curator local server URL notification retained',
      'Search curator is running, but the browser did not open automatically.' in log)

report = {
    'classification': 'FACT', 'scope': 'Actual tablet prefix only; installed APK 673e. No upcoming model-fix APK evidence.',
    'inputs': BOUND, 'installedApk': installed, 'deployedClosure': deployed,
    'fixedWebIndexSha256': payload[WEB]['sha256'],
    'modelRouteSha256': BOUND['tablet/models-web-route.actual.json']['sha256'],
    'vm': {k: v for k, v in vm.items() if k not in ['journal', 'commands']},
    'commandSources': {k: command_paths[k] for k in ['websearch', 'curator']},
    'toolChains': chains, 'ui': ui,
    'modelRequests': [{'serverLine': line, 'at': x['at'], 'requestSha256': x['requestSha256'],
                       'completedToolMessages': x['completedToolMessages']} for line, x in model_requests],
    'fifthRequestLastUser': last_user, 'subsequentCustomResults': custom_results,
    'httpGets': http_gets, 'checks': checks,
    'satisfied': sum(x['satisfied'] for x in checks), 'different': sum(not x['satisfied'] for x in checks),
    'boundaries': [
        {'classification': 'FACT', 'text': 'Initial session prefix ends after first final assistant response. Separately pulled session-after-commands preserves that prefix and contains curator-config off, the exact empty search custom message sent as fifth request user content, and the fifth assistant completion.'},
        {'classification': 'FACT', 'text': 'Fixed package /websearch runs a local HTTP curator/browser workflow. App hint saying terminal UI is inaccurate for this fixed package; command still forwards. See route-source-review.md.'},
        {'classification': 'FACT', 'text': 'Actual log shows xdg-open EACCES and a manual localhost URL; fifth model request carries empty curator results. No full curator GUI/search completion claim.'},
        {'classification': 'FACT', 'text': 'Five controlled model HTTP requests occurred. Mock usage 0 is fixture protocol, not proof all slash workflows make zero model calls.'},
        {'classification': 'UNKNOWN', 'text': 'Public/paid providers, PDF/video/native optional paths and general Android browser availability require separate authorized inputs and actual evidence.'},
        {'classification': 'UNKNOWN', 'text': 'Upcoming model picker fix has no evidence in this frozen prefix; it requires independent installed/source binding and rerun.'},
        {'classification': 'INFERENCE', 'text': 'Tool/session/server/UI agreement supports this controlled fixture route. It does not prove arbitrary web sources or curator GUI support.'},
    ],
}
(OUT / 'ANALYSIS.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'satisfied': report['satisfied'], 'different': report['different'],
                  'modelRequests': len(model_requests), 'tools': len(chains),
                  'installedApk': APK}, ensure_ascii=False))
sys.exit(1 if report['different'] else 0)
