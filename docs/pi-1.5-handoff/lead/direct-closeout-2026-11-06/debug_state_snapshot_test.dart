import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/session_manager.dart';
import 'engine_lifecycle_test.dart' show Fixture, LocalProcess;
import 'session_runtime_test.dart' show Workspaces, reply;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late Fixture f;
  late SessionManager sessions;
  late LocalProcess process;
  late File target;
  late Map<String, dynamic> state;
  setUp(() async {
    f = Fixture();
    sessions = SessionManager(service: f.service, workspace: Workspaces(f.root));
    await f.service.start();
    process = f.launcher.processes.single;
    target = File('${f.root.path}/ds6-current-state.json');
    state = {'sessionFile': '/data/user/0/com.pipocket.pipoc.debug/files/pihome/sessions/probe.jsonl',
      'sessionId': 'probe-test-session',
      'model': {'provider': 'probe-local', 'id': 'probe-faux', 'apiKey': 'FAKE-NOT-FOR-OUTPUT'},
      'isStreaming': false, 'isCompacting': false,
      'messages': ['FAKE-PRIVATE-CONTENT']};
    process.receive = (command) => reply(process, command,
        data: command['type'] == 'get_tree' ? {'leafId': 'leaf-1', 'tree': ['FAKE-TREE']} : state);
  });
  tearDown(() async { await f.dispose(); });

  Future<void> query(String nonce) async => (sessions as dynamic).writeDebugStateSnapshot(nonce);
  const nonce = 'probe_nonce_20261106_a';

  test('actual session state query publishes only whitelisted identity and no prompt', () async {
    Object? failure;
    try { await query(nonce); } catch (error) { failure = error; }
    expect(failure, isNull);
    expect(target.existsSync(), isTrue);
    final data = jsonDecode(target.readAsStringSync()) as Map;
    expect(data['ok'], isTrue);
    expect(data['requestNonce'], nonce);
    expect(data['sessionId'], state['sessionId']);
    expect(data['sessionFile'], state['sessionFile']);
    expect(data['leafId'], 'leaf-1');
    expect(data['model'], {'provider': 'probe-local', 'id': 'probe-faux'});
    expect(data['enginePid'], process.pid);
    expect(data['generationId'], f.service.sessionToken.generationId);
    expect(data['completedAtMs'], isA<int>());
    final proof = Platform.environment['DEBUG_STATE_PROOF'];
    if (proof != null) File(proof).writeAsBytesSync(target.readAsBytesSync());
    expect(target.readAsStringSync(), isNot(contains('FAKE-')));
    expect(process.commands.where((c) => c['type'] == 'prompt'), isEmpty);
  });

  test('model change during query replaces old success with failure', () async {
    await query(nonce);
    var calls = 0;
    process.receive = (command) {
      if (command['type'] == 'get_tree') { reply(process, command, data: {'leafId': 'leaf-1'}); return; }
      calls++;
      reply(process, command, data: {...state, if (calls > 1) 'model': {'provider': 'probe-other', 'id': 'other'}});
    };
    await expectLater(query('probe_nonce_20261106_b'), throwsA(anything));
    final data = jsonDecode(target.readAsStringSync()) as Map;
    expect(data['ok'], isFalse);
    expect(data['requestNonce'], 'probe_nonce_20261106_b');
    expect(data.containsKey('model'), isFalse);
  });

  test('branch changes and failed RPC cannot publish success', () async {
    var trees = 0;
    process.receive = (command) {
      if (command['type'] == 'get_tree') { reply(process, command, data: {'leafId': 'leaf-${++trees}'}); }
      else { reply(process, command, data: state); }
    };
    await expectLater(query(nonce), throwsA(anything));
    expect((jsonDecode(target.readAsStringSync()) as Map)['ok'], isFalse);
    process.receive = (command) => reply(process, command, success: false);
    await expectLater(query('probe_nonce_20261106_c'), throwsA(anything));
    expect((jsonDecode(target.readAsStringSync()) as Map)['ok'], isFalse);
  });

  test('stop during query invalidates identity and preserves failure response', () async {
    final waiting = Completer<void>();
    process.receive = (command) { if (!waiting.isCompleted) waiting.complete(); };
    final result = query(nonce);
    final expectation = expectLater(result, throwsA(anything));
    await waiting.future;
    await f.service.stop();
    await expectation;
    expect((jsonDecode(target.readAsStringSync()) as Map)['ok'], isFalse);
  });

  test('invalid nonce and malformed engine state fail closed', () async {
    final before = process.commands.length;
    await expectLater(query('../unsafe'), throwsA(anything));
    expect(process.commands.length, before);
    expect(target.existsSync(), isFalse);
    state['isStreaming'] = 'false';
    await expectLater(query(nonce), throwsA(anything));
    expect((jsonDecode(target.readAsStringSync()) as Map)['ok'], isFalse);
  });
}
