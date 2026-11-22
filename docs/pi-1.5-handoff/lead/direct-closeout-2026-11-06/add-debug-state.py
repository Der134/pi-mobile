from pathlib import Path
import hashlib
import json

out = Path(__file__).resolve().parent
repo = Path(json.loads((out / 'TEMP.json').read_text())['repo'])
changes = []
def edit(relative, old, new):
    p = repo / relative
    before = p.read_bytes(); eol = '\r\n' if b'\r\n' in before else '\n'
    a, b = old.replace('\n', eol).encode('utf8'), new.replace('\n', eol).encode('utf8')
    assert before.count(a) == 1, relative
    after = before.replace(a, b)
    saved = out / 'debug-state-before' / relative
    saved.parent.mkdir(parents=True, exist_ok=True); saved.write_bytes(before)
    p.write_bytes(after)
    changes.append({'path': relative, 'beforeSha256': hashlib.sha256(before).hexdigest(), 'afterSha256': hashlib.sha256(after).hexdigest()})

edit('app/lib/engine_service.dart',
     '  bool get isRunning => status.value == EngineStatus.running && (_current?.acceptingRpc ?? false);',
     '  bool get isRunning => status.value == EngineStatus.running && (_current?.acceptingRpc ?? false);\n  int? get currentProcessId => isRunning ? _current?.process.pid : null;')
edit('app/lib/session_manager.dart', "import 'engine_setup.dart';", "import 'engine_setup.dart';\nimport 'config_store.dart';")
edit('app/lib/session_manager.dart', '  /// 从 get_state 同步当前会话文件路径（内部方法）', '''  /// Debug-only, nonce-bound identity query. Never writes messages or credentials.
  Future<void> writeDebugStateSnapshot(String nonce) async {
    if (!kDebugMode) throw UnsupportedError('仅调试包提供状态查询');
    if (nonce.length < 16 || nonce.length > 96 ||
        RegExp(r'[^A-Za-z0-9_-]').hasMatch(nonce)) {
      throw ArgumentError('无效的状态查询标识');
    }
    final support = _svc.currentLaunchSpec?.supportPath ??
        (await EngineSetup.supportDir()).path;
    final target = File('$support/ds6-current-state.json');
    final result = <String, dynamic>{
      'schemaVersion': 1, 'requestNonce': nonce, 'ok': false,
    };
    try {
      final ticket = captureRead();
      final pid = _svc.currentProcessId;
      if (ticket == null || pid == null) throw const SessionOperationCancelled();
      Map<String, dynamic> identity(Map<String, dynamic> response) {
        _ensureRpcOk(response, 'get_state');
        final data = response['data'];
        final model = data is Map ? data['model'] : null;
        if (data is! Map || model is! Map ||
            data['sessionFile'] is! String || (data['sessionFile'] as String).isEmpty ||
            data['sessionId'] is! String || (data['sessionId'] as String).isEmpty ||
            model['provider'] is! String || (model['provider'] as String).isEmpty ||
            model['id'] is! String || (model['id'] as String).isEmpty ||
            data['isStreaming'] is! bool || data['isCompacting'] is! bool) {
          throw const RpcException('引擎未提供完整的当前会话状态');
        }
        return {'sessionFile': data['sessionFile'], 'sessionId': data['sessionId'],
          'model': {'provider': model['provider'], 'id': model['id']},
          'isStreaming': data['isStreaming'], 'isCompacting': data['isCompacting']};
      }
      Future<Map<String, dynamic>> query(String type) =>
          readRpc(ticket, {'type': type}, timeout: const Duration(seconds: 8));
      final first = identity(await query('get_state'));
      final tree = await query('get_tree');
      _ensureRpcOk(tree, 'get_tree');
      final second = identity(await query('get_state'));
      final treeAgain = await query('get_tree');
      _ensureRpcOk(treeAgain, 'get_tree');
      final data = tree['data'];
      final again = treeAgain['data'];
      if (!accepts(ticket) || _svc.currentProcessId != pid ||
          jsonEncode(first) != jsonEncode(second) || data is! Map || again is! Map ||
          !data.containsKey('leafId') || !again.containsKey('leafId') ||
          (data['leafId'] != null && data['leafId'] is! String) ||
          data['leafId'] != again['leafId']) {
        throw const SessionOperationCancelled();
      }
      result.addAll({...second, 'leafId': data['leafId'], 'enginePid': pid,
        'generationId': ticket.engine.generationId, 'stopIntent': ticket.engine.stopIntent,
        'ok': true});
    } finally {
      result['completedAtMs'] = DateTime.now().millisecondsSinceEpoch;
      await ConfigStore.atomicWrite(target, jsonEncode(result));
    }
  }

  /// 从 get_state 同步当前会话文件路径（内部方法）''')
edit('app/lib/chat_page.dart', "      case 'help':\n        _note(helpText());", """      case 'probe-state':
        if (!kDebugMode) {
          _note('此命令仅供调试包使用。');
          return true;
        }
        try {
          await _sess.writeDebugStateSnapshot(cmd.arg);
          _note('本地状态查询完成。');
        } catch (e) {
          _note('本地状态查询失败：${redactForUi(e)}');
        }
        return true;

      case 'help':
        _note(helpText());""")
(out / 'DEBUG-STATE-CHANGES.json').write_text(json.dumps(changes, indent=2), encoding='utf8')
print(json.dumps({'changed': [r['path'] for r in changes]}))
