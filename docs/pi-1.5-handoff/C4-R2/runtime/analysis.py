"""Read existing C4-R2 artifacts only; never contacts a device or an engine."""
import hashlib
import json
import pathlib
import re
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
R2 = HERE.parent
TABLET = R2 / 'tablet'
WORKSPACE = HERE.parents[3]
LOG = TABLET / 'engine-runtime.log'
INPUTS = {}
CHECKS = []


def fingerprint(path):
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    name = str(path.relative_to(WORKSPACE))
    INPUTS[name] = {'sha256': digest.hexdigest(), 'bytes': path.stat().st_size}
    return INPUTS[name]['sha256']


def read(path):
    raw = path.read_bytes()
    name = str(path.relative_to(WORKSPACE))
    INPUTS[name] = {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw)}
    if path.name in ('commands.jsonl', 'engine-runtime.log'):
        snapshot = HERE / f"{path.stem}-{INPUTS[name]['sha256']}{path.suffix}"
        snapshot.write_bytes(raw)
        INPUTS[name]['snapshot'] = str(snapshot.relative_to(WORKSPACE))
    return raw


def check(name, actual, expected=True, evidence=None, missing=None):
    CHECKS.append({'name': name, 'classification': 'UNKNOWN' if missing else 'FACT',
                   'verified': None if missing else actual == expected,
                   'actual': actual, 'expected': expected, 'evidence': evidence or [],
                   'missingEvidence': missing})


def nodes(value):
    if isinstance(value, list):
        return [node for child in value for node in nodes(child)]
    if isinstance(value, dict):
        return [value] + [node for key in ('children', 'content') for node in nodes(value.get(key, []))]
    return []


def ui(label, expected):
    path = TABLET / f'{label}.json'
    if not path.exists():
        check(label, None, [expected], missing=f'Need {path.name}')
        return
    found = [n.get('text', '') for n in nodes(json.loads(read(path))) if n.get('class') == 'android.widget.EditText']
    check(label, found, [expected], [str(path.relative_to(WORKSPACE))])
    shot = TABLET / f'{label}.png'
    gate_only = not shot.exists()
    if not shot.exists():
        shot = TABLET / f'{label}-dimension.stdout'
    if shot.exists():
        raw = read(shot)
        size = list(struct.unpack('>II', raw[16:24])) if raw[:8] == b'\x89PNG\r\n\x1a\n' else None
        kind = ' pre-action dimension-gate PNG' if gate_only else ' recorded screenshot PNG'
        check(label + kind + ' size', size in ([2136, 3200], [3200, 2136]), evidence=[str(shot.relative_to(WORKSPACE))])


def main():
    if not LOG.exists():
        print(json.dumps({'classification': 'UNKNOWN', 'scope': 'No frame result generated before the raw log arrives',
                          'missingEvidence': str(LOG), 'next': 'Root pulls its debug log, then reruns this local script'}))
        return 2
    fingerprint(pathlib.Path(__file__))
    archive = R2.parent / 'C3-R4/final-v2/candidate-source.zip'
    check('final-v2 source identity', fingerprint(archive),
          '9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c', [str(archive.relative_to(WORKSPACE))])
    installed_path = TABLET / 'INSTALLED-APK.json'
    installed = json.loads(read(installed_path))
    expected_apk = 'c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6'
    check('root installed APK binding record', [installed['devicePulledSha256'], installed['candidateSha256']],
          [expected_apk, expected_apk], [str(installed_path.relative_to(WORKSPACE))])
    package_path = R2 / 'package-prep/payload/pihome/npm/node_modules/pi-powerline-footer/index.ts'
    check('local deployed-package input identity', fingerprint(package_path),
          '006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51', [str(package_path.relative_to(WORKSPACE))])
    runtime_binding_path = TABLET / 'RUNTIME-BINDING.json'
    runtime_binding = json.loads(read(runtime_binding_path))
    payload = json.loads(read(R2 / 'package-prep/PAYLOAD-SHA256.json'))
    deployed = runtime_binding['files']
    matching_hashes = True
    for index, (name, entry) in enumerate(deployed.items()):
        actual = read(TABLET / f'runtime-sha-{index}.stdout').decode('utf-8').split()[0]
        matching_hashes &= actual == entry['actualSha256'] == entry['expectedSha256'] == payload[name]['sha256']
    check('34 deployed package hashes and original collector stdout', [len(deployed), matching_hashes], [34, True],
          [str(runtime_binding_path.relative_to(WORKSPACE))])
    stat_path = TABLET / 'runtime-cwd-alias.stdout'
    aliases = [line.strip().split(',', 1) for line in read(stat_path).decode('utf-8').splitlines() if line.strip()]
    alias_expected = ['/data/data/com.pipocket.pipoc.debug/files', '/data/user/0/com.pipocket.pipoc.debug/files']
    check('cwd aliases have same observed dev:inode', len(aliases) == 2 and [item[1] for item in aliases] == alias_expected
          and aliases[0][0] == aliases[1][0], evidence=[{'path': str(stat_path.relative_to(WORKSPACE)), 'rows': aliases}])
    commands = [json.loads(line) for line in read(TABLET / 'commands.jsonl').decode('utf-8').splitlines() if line.strip()]
    stat_attempts = [entry for entry in commands if entry['name'] == 'runtime-cwd-alias']
    raw = read(LOG)
    pattern = re.compile(r'\[ext-ui ([^\]]+)\] (\{.*\})$')
    frames, parse_errors = [], []
    for line_number, text in enumerate(raw.decode('utf-8', 'replace').splitlines(), 1):
        matched = pattern.search(text)
        if matched:
            try:
                frame = json.loads(matched.group(2))
            except json.JSONDecodeError as error:
                parse_errors.append({'line': line_number, 'error': str(error)})
                continue
            frames.append({'index': len(frames), 'line': line_number, 'tag': matched.group(1), 'frame': frame})
    check('ext-ui log JSON parsing', parse_errors, [], [str(LOG.relative_to(WORKSPACE))])

    def pair(title, after=-1, cancelled=False, contains=None, exact=None):
        for request in frames:
            q = request['frame']
            if request['index'] <= after or q.get('method') != 'select' or not q.get('title', '').startswith(title):
                continue
            for reply in frames[request['index'] + 1:]:
                a = reply['frame']
                if a.get('type') != 'extension_ui_response' or a.get('id') != q.get('id'):
                    continue
                matches = a.get('cancelled') is True if cancelled else (
                    contains in str(a.get('value', '')) if contains is not None else a.get('value') == exact)
                if matches:
                    assert q['id'] == a['id']
                    if not cancelled:
                        assert a['value'] in q['options'], f"Reply not in original options at log line {reply['line']}"
                    return {'request': request, 'reply': reply}
        return None

    def observed(name, item, need):
        check(name, bool(item) if item else None, evidence=[item] if item else [], missing=None if item else need)

    cancelled = pair('Powerline queue', cancelled=True)
    observed('queue cancelled reply has same request id', cancelled, 'Need select and same-ID cancelled=true reply in captured log')
    selected = pair('Powerline queue', after=cancelled['reply']['index'] if cancelled else -1, contains='probe-C4-queue')
    edited = pair('Queue item probe-C4-queue', after=selected['reply']['index'] if selected else -1, contains='Edit in prompt')
    observed('queue item then Edit selected with same-ID replies', edited if selected else None,
             'Need item selection and Edit selection with their original option values and matching IDs')

    def editor(text, after=-1):
        return next((f for f in frames if f['index'] > after and f['frame'].get('method') == 'set_editor_text'
                     and f['frame'].get('text') == text), None)

    queued_text = editor('probe-C4-queued-text', edited['reply']['index']) if edited else None
    observed('Edit followed by exact editorText', queued_text, 'Need exact queued text after the Edit reply')
    cleared = next((f for f in frames if queued_text and f['index'] > queued_text['index']
                    and f['frame'].get('widgetKey') == 'powerline-queue-preview'
                    and f['frame'].get('method') == 'setWidget' and f['frame'].get('widgetLines') is None), None)
    observed('queue widget key cleared after Edit', cleared, 'Need a later same-key frame with absent/null widgetLines; empty array is not a key clear')
    history = pair('Prompt history', contains='Stashed prompts')
    stash = pair('Stash history', after=history['reply']['index'] if history else -1, contains='probe-C4-stashed-text')
    insert = pair('Stashed prompt', after=stash['reply']['index'] if stash else -1, exact='Insert')
    stashed_text = editor('probe-C4-stashed-text', insert['reply']['index']) if insert and stash and history else None
    observed('stash same-ID selection chain then exact editorText', stashed_text,
             'Need Prompt history, Stash history, Insert matched replies and subsequent exact stash editorText')
    for label, expected in [('71-queue-editor', 'probe-C4-queued-text'), ('75-draft-remount', 'probe-C4-new-draft'),
                            ('85-stash-editor', 'probe-C4-stashed-text'),
                            ('115-engine-change-draft', 'probe-C4-engine-change-draft')]:
        ui(label, expected)
    queues = {}
    for label, status in [('queue-after-cancel', 'queued'), ('queue-after-edit', 'sent')]:
        path = TABLET / f'{label}.actual.jsonl'
        if path.exists():
            rows = [json.loads(line) for line in read(path).decode('utf-8').splitlines() if line.strip()]
            queues[label] = [row for row in rows if row.get('id') == 'probe-C4-queue']
            check(label + ' file reread', [row.get('status') for row in queues[label]], [status], [str(path.relative_to(WORKSPACE))])
        else:
            check(label, None, [status], missing=f'Need {path.name}')
    ui_path = TABLET / '56-runtime.json'
    displayed = '\n'.join(n.get('text', '') + '\n' + n.get('content-desc', '') for n in nodes(json.loads(read(ui_path))))
    widgets = [f for f in frames if f['frame'].get('method') == 'setWidget' and f['frame'].get('widgetLines')]
    for key in ('powerline-status', 'powerline-queue-preview'):
        matching = next((f for f in widgets if f['frame'].get('widgetKey') == key
                         and all(line in displayed for line in f['frame']['widgetLines'])), None)
        observed(key + ' raw text also present in 56 semantics', matching, 'Need raw widget lines and matching visible semantics in 56-runtime.json')
    disabled = next((f for f in frames if f['frame'].get('method') == 'notify' and f['frame'].get('message') == 'Powerline disabled'), None)
    enabled = next((f for f in frames if disabled and f['index'] > disabled['index']
                    and f['frame'].get('method') == 'notify' and f['frame'].get('message') == 'Powerline enabled'), None)
    off_cancel = pair('Powerline queue', after=disabled['index'], cancelled=True) if disabled else None
    if disabled and enabled and off_cancel and off_cancel['reply']['index'] < enabled['index']:
        enable_setup = next((f for f in frames if off_cancel['reply']['index'] < f['index'] < enabled['index']
                             and f['frame'].get('method') == 'setWidget' and f['frame'].get('widgetKey') == 'powerline-top'
                             and f['frame'].get('widgetLines') is None), None)
        if enable_setup:
            leaked = [f for f in frames if disabled['index'] < f['index'] < enable_setup['index']
                      and f['frame'].get('method') == 'setWidget' and f['frame'].get('widgetLines')]
            check('disabled -> queue cancel until next enable setup has no nonempty widgets', len(leaked), 0,
                  [{'disabled': disabled, 'cancel': off_cancel, 'nextEnableSetup': enable_setup, 'enabledNotice': enabled}])
        else:
            check('disabled interval endpoint', None, missing='Need next enable setup boundary; enabled notice follows actual setup/publication')
        cleared_keys = {f['frame'].get('widgetKey') for f in frames[max(0, disabled['index'] - 12):disabled['index']]
                        if f['frame'].get('method') == 'setWidget' and f['frame'].get('widgetLines') is None}
        check('disabled clears both status and queue keys', {'powerline-status', 'powerline-queue-preview'} <= cleared_keys,
              evidence=[{'keys': sorted(key for key in cleared_keys if key), 'notify': disabled}])
    else:
        check('disabled/cancel/enabled raw sequence', None, missing='Need ordered disabled notice, queue-cancel reply and enabled notice')
    for label, expected_present in [('97-disabled', False), ('104-off-after-cancel', False), ('111-enabled', True)]:
        path = TABLET / f'{label}.json'
        if path.exists():
            visible = '\n'.join(n.get('text', '') + '\n' + n.get('content-desc', '') for n in nodes(json.loads(read(path))))
            present = [f'组件 {key}（' in visible for key in ('powerline-status', 'powerline-queue-preview')]
            check(label + ' actual widget markers in semantics', present, [expected_present, expected_present], [str(path.relative_to(WORKSPACE))])
        else:
            check(label, None, missing=f'Need {path.name}')
    stages = ['95-send-tap', '97-disabled-layout', '101-send-tap', '102-cancel-tap', '104-off-after-cancel-layout', '108-send-tap', '111-enabled-layout']
    action_times = [next((entry['at'] for entry in commands if entry['name'] == name), None) for name in stages]
    check('97/104/111 root action order', all(value is not None for value in action_times) and action_times == sorted(action_times),
          evidence=[dict(zip(stages, action_times))])
    pending = [f for f in frames if f['frame'].get('method') == 'select'
               and not any(r['frame'].get('type') == 'extension_ui_response' and r['frame'].get('id') == f['frame'].get('id') for r in frames)]
    limits = ['This is local analysis of root-captured artifacts; no independent ADB or visual judgment.',
              'Missing frames mean UNKNOWN for this capture, not proof of product absence or a reply reaching the engine.',
              'The source identity row checks workspace inputs and the root-installed-APK record, not a fresh device pull.',
              '75 and 115 are semantics dumps with dimension-gate PNGs, not separately saved or visually reviewed screenshots by this script.',
              '115 records the surviving draft after the root stop/start action sequence; no session-ID switch is inferred from a later page title.',
              '34-file and cwd equivalence results refer to the root collector stdout and its captured binding record; this script made no device calls.',
              'The command journal contains reseeding stages, including after 88; sent after Edit does not imply that the final reseeded queue remains empty.',
              'Enable calls setupCustomEditor before its enabled notice. The off interval ends at the observed next setup clear burst, not at that later notice.',
              'Successful get_commands is not logged here; actual sourceInfo.path/command-cache evidence is separate.',
              'This report does not close cross-process configuration races, web-access, billing, phone tests or cleanup.']
    result = {'classification': 'FACT', 'scope': 'C4-R2 tablet queue/stash/widget captured invariants only',
              'declaredDeviceLogPath': '/data/user/0/com.pipocket.pipoc.debug/files/logs/engine-2026-11-05.log',
              'extUiFrames': len(frames), 'checks': CHECKS, 'unpairedSelectRequests': pending, 'limits': limits,
              'collectorStatAttempts': stat_attempts,
              'collectorCaveat': 'First stat attempt has exit 1, later no-space format has exit 0. Same stdout/stderr paths were overwritten; the first stderr text is not retained here and its exact error cause is not established by this report.',
              'inputs': INPUTS}
    (HERE / 'ANALYSIS.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    rows = ['# C4-R2 本地原始帧与页面核对', '', '**FACT**：只分析 root 已归档的平板文件；实际帧、ID、行号和完整输入 SHA 见 ANALYSIS.json。', '',
            '| 核对项 | 结果 |', '|---|---|']
    for item in CHECKS:
        outcome = 'FACT：本次证据满足' if item['verified'] is True else 'FACT：本次值与预期不同' if item['verified'] is False else 'UNKNOWN：' + item['missingEvidence']
        rows.append(f"| {item['name']} | {outcome} |")
    rows += ['', '**UNKNOWN**：以上不扩大为完整 C4 验收；缺失/范围限制如下。', ''] + ['- ' + limit for limit in limits]
    rows += ['', '**FACT**：首个新增 off 窗口检查把 enabled 通知错误当作实际启用起点，误计启用 setup 提前发布的两帧；该初稿保留在 ANALYSIS-before-enable-window-correction.json。现按固定源码的 setup→发布→通知顺序、实际 clear burst 与 97/104/111 语义树共同核对，未修改原始设备日志。']
    rows += ['', '**FACT**：采集命令表保留第一次含空格 stat 格式的退出 1 与后续无空格格式退出 0；同名 stdout/stderr 已被后次采集覆盖，原第一次 stderr 文本未保留，本报告不认定其具体错误原因。最终目录同一性取自当前 stat 原始 stdout 的相同 dev:inode，完整命令快照与 SHA 已归档。']
    (HERE / 'ANALYSIS.md').write_text('\n'.join(rows) + '\n', encoding='utf-8')
    (HERE / 'SOURCE-BINDING.json').write_text(json.dumps(INPUTS, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'checks': len(CHECKS), 'verified': sum(c['verified'] is True for c in CHECKS),
                      'different': sum(c['verified'] is False for c in CHECKS), 'unknown': sum(c['verified'] is None for c in CHECKS),
                      'extUiFrames': len(frames)}, ensure_ascii=False))
    return 1 if any(c['verified'] is False for c in CHECKS) else 2 if any(c['verified'] is None for c in CHECKS) else 0


if __name__ == '__main__':
    sys.exit(main())
