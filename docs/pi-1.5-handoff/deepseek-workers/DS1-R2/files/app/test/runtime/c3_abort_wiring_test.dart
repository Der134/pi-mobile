import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/chat_page.dart';
import 'package:pipocket/chat_reducer.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/session_manager.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'engine_lifecycle_test.dart' show Fixture, LocalProcess, tick;
import 'session_runtime_test.dart' show Workspaces, reply;
import 'settings_override.dart';

class AbortTimeout extends EngineScheduler {
  @override Timer timer(Duration delay, void Function() action) =>
      super.timer(delay == const Duration(seconds: 30) ? const Duration(milliseconds: 100) : delay, action);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late Fixture fixture;
  late SessionManager sessions;
  late ChatReducer reducer;
  late EngineService engine;
  late LocalProcess process;
  late Object consumer;
  late StreamSubscription<Map<String, dynamic>> events;
  setUp(() async {
    fixture = Fixture();
    engine = EngineService(settingsTransactionOverride: skipSettingsTransaction, launcher: fixture.launcher, startupIo: fixture.startup, platform: fixture.native, scheduler: AbortTimeout());
    sessions = SessionManager(service: engine, workspace: Workspaces(fixture.root));
    reducer = ChatReducer();
    consumer = sessions.attachConsumer();
    events = engine.events.listen((e) => sessions.consumeRunEvent(e, consumer, () => reducer.handleEvent(e)));
    await engine.start();
    process = fixture.launcher.processes.single..allowPrompt = true;
  });
  tearDown(() async { await events.cancel(); sessions.detachConsumer(consumer); await engine.stop(); await fixture.dispose(); });
  test('actual abort entry retains each card from device trace', () async {
    final path = Platform.environment['C3_ABORT_TRACE']!;
    final rows = File(path).readAsLinesSync().map((s) => jsonDecode(s) as Map<String, dynamic>);
    Future<Map<String, dynamic>>? stopping;
    for (final row in rows) {
      if (row['raw'] is! String) continue;
      final frame = jsonDecode(row['raw'] as String) as Map<String, dynamic>;
      if (row['phase'] == 'send' && frame['type'] == 'abort') {
        stopping = abortChatRun(sessions, reducer);
        await stopping;
      } else if (row['phase'] == 'line' && frame['type'] != 'response') {
        process.emit(frame);
        await tick(2);
      }
    }
    expect(stopping, isNotNull);
    final cards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
    expect(cards.map((b) => b.id).toSet(), {'c1-r2-1-A','c1-r2-1-B','c1-r2-1-C'});
    for (final card in cards) {
      final label = card.id.substring(card.id.length - 1);
      expect(card.output, contains('partial-$label-3'));
      expect(card.images.length, 1);
      expect(card.aborted, isFalse);
      expect(card.isError, isTrue);
    }
    final previousDuration = reducer.liveStats.toolSeconds ?? 0;
    await sessions.runPrompt({'type': 'prompt', 'message': 'C1_R2 success'});
    final success = File(path.replaceAll('trace-abort', 'trace-success')).readAsLinesSync();
    for (final line in success) {
      final row = jsonDecode(line) as Map<String, dynamic>;
      if (row['phase'] != 'line' || row['raw'] is! String) continue;
      final frame = jsonDecode(row['raw'] as String) as Map<String, dynamic>;
      if (frame['type'] == 'response') continue;
      process.emit(frame); await tick(2);
    }
    expect(reducer.liveStats.toolSeconds, greaterThan(previousDuration));
    final finalCards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
    for (final label in ['A', 'B', 'C']) {
      final fresh = finalCards.lastWhere((b) => b.id == 'c1-r2-1-$label');
      expect(fresh.output, contains('FINAL-$label'));
      expect(fresh.aborted, isFalse);
    }
  });

  test('no task rejects before recording intent', () async {
    expect(() => abortChatRun(sessions, reducer), throwsA(isA<RpcException>()));
    expect(process.commands.where((c) => c['type'] == 'abort'), isEmpty);
  });

  test('unwritten abort does not mark running cards', () async {
    process.emit({'type': 'agent_start'}); await tick();
    process.emit({'type': 'tool_execution_start', 'toolCallId': 'c1-r2-1-A', 'toolName': 'c1_multi'}); await tick();
    await process.stdin.close();
    await expectLater(abortChatRun(sessions, reducer), throwsA(isA<RpcNotWrittenException>()));
    final card = reducer.msgs.expand((m) => m.blocks).singleWhere((b) => b.kind == 'tool');
    expect(card.runningTool, isTrue); expect(card.aborted, isFalse);
  });

  test('rejected abort does not mark running cards', () async {
    process.emit({'type': 'agent_start'}); await tick();
    process.emit({'type': 'tool_execution_start', 'toolCallId': 'c1-r2-1-A', 'toolName': 'c1_multi'}); await tick();
    process.receive = (c) => reply(process, c, success: c['type'] != 'abort');
    await expectLater(abortChatRun(sessions, reducer), throwsA(isA<AbortRejectedException>()));
    final card = reducer.msgs.expand((m) => m.blocks).singleWhere((b) => b.kind == 'tool');
    expect(card.runningTool, isTrue); expect(card.aborted, isFalse);
  });

  test('timeout is unknown until settled confirms actual abort', () async {
    final rows = File(Platform.environment['C3_ABORT_TRACE']!).readAsLinesSync().map((s) => jsonDecode(s) as Map<String, dynamic>);
    process.receive = (c) { if (c['type'] != 'abort') reply(process, c); };
    var requested = false;
    for (final row in rows) {
      if (row['raw'] is! String) continue;
      final frame = jsonDecode(row['raw'] as String) as Map<String, dynamic>;
      if (row['phase'] == 'send' && frame['type'] == 'abort') {
        requested = true;
        await expectLater(abortChatRun(sessions, reducer), throwsA(isA<RpcException>()));
      } else if (row['phase'] == 'line' && frame['type'] != 'response') {
        if (frame['type'] == 'agent_settled') {
          final cards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
          expect(cards.length, 3);
          expect(cards.every((b) => !b.aborted), isTrue);
        }
        process.emit(frame); await tick(2);
      }
    }
    expect(requested, isTrue);
    final cards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
    expect(cards.length, 3); expect(cards.every((b) => !b.aborted && b.isError), isTrue);
  });


  test('switching rejects abort synchronously', () async {
    final changing = sessions.switchSession('isolated-test-session');
    expect(() => abortChatRun(sessions, reducer), throwsA(isA<RpcException>()));
    await changing;
    expect(process.commands.where((c) => c['type'] == 'abort'), isEmpty);
  });

  test('duplicate end by ID cannot fill a different same-name card', () async {
    final path = Platform.environment['C3_ABORT_TRACE']!.replaceAll('trace-abort', 'trace-success');
    final rows = File(path).readAsLinesSync().map((s) => jsonDecode(s) as Map<String, dynamic>);
    var duplicated = false;
    for (final row in rows) {
      if (row['phase'] != 'line' || row['raw'] is! String) continue;
      final frame = jsonDecode(row['raw'] as String) as Map<String, dynamic>;
      if (frame['type'] == 'response') continue;
      process.emit(frame); await tick(2);
      if (!duplicated && frame['type'] == 'tool_execution_end') {
        final before = reducer.liveStats.toolSeconds;
        process.emit(frame); await tick(2); duplicated = true;
        expect(reducer.liveStats.toolSeconds, before);
      }
    }
    final cards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
    expect(duplicated, isTrue); expect(cards.length, 3);
    for (final card in cards) {
      final label = card.id.substring(card.id.length - 1);
      expect(card.output, contains('FINAL-$label'));
      expect(card.output, isNot(contains('partial-')));
      expect(card.images.length, 1);
    }
  });

  test('completed card is not labelled aborted', () async {
    final path = Platform.environment['C3_ABORT_TRACE']!;
    final rows = File(path).readAsLinesSync().map((s) => jsonDecode(s) as Map<String, dynamic>);
    final successRows = File(path.replaceAll('trace-abort', 'trace-success')).readAsLinesSync()
        .map((s) => jsonDecode(s) as Map<String, dynamic>);
    final successA = successRows.where((r) => r['phase'] == 'line' && r['raw'] is String)
        .map((r) => jsonDecode(r['raw'] as String) as Map<String, dynamic>)
        .firstWhere((e) => e['type'] == 'tool_execution_end' && e['toolCallId'] == 'c1-r2-1-A');
    for (final row in rows) {
      if (row['raw'] is! String) continue;
      final frame = jsonDecode(row['raw'] as String) as Map<String, dynamic>;
      if (row['phase'] == 'send' && frame['type'] == 'abort') {
        process.emit(successA); await tick(2);
        await abortChatRun(sessions, reducer);
      } else if (row['phase'] == 'line' && frame['type'] != 'response') {
        process.emit(frame); await tick(2);
      }
    }
    final cards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
    expect(cards.length, 3);
    final a = cards.singleWhere((b) => b.id == 'c1-r2-1-A');
    expect(a.aborted, isFalse); expect(a.isError, isFalse); expect(a.output, contains('FINAL-A'));
    expect(cards.where((b) => b.id != a.id).every((b) => !b.aborted && b.isError), isTrue);
  });

  test('old generation terminal cannot mutate current reducer', () async {
    final old = engine.sessionToken;
    await engine.restart();
    final event = <String, dynamic>{'type':'agent_settled','aborted':true,
      '_pipocket': (seq: 1, generationId: old.generationId!, stopIntent: old.stopIntent)};
    var called = false;
    final result = sessions.consumeRunEvent(event, consumer, () { called = true; return reducer.handleEvent(event); });
    expect(result, isNull); expect(called, isFalse);
  });


  test('abort requested before agent start keeps later trace cards', () async {
    await sessions.runPrompt({'type': 'prompt', 'message': 'C1_R2 abort'});
    await abortChatRun(sessions, reducer);
    final rows = File(Platform.environment['C3_ABORT_TRACE']!).readAsLinesSync();
    for (final line in rows) {
      final row = jsonDecode(line) as Map<String, dynamic>;
      if (row['phase'] != 'line' || row['raw'] is! String) continue;
      final frame = jsonDecode(row['raw'] as String) as Map<String, dynamic>;
      if (frame['type'] == 'response') continue;
      process.emit(frame); await tick(2);
    }
    final cards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
    expect(cards.length, 3);
    expect(cards.every((b) => !b.aborted && b.isError), isTrue);
  });


  test('rejected retry does not erase earlier unconfirmed attempt', () async {
    final rows = File(Platform.environment['C3_ABORT_TRACE']!).readAsLinesSync();
    process.receive = (c) { if (c['type'] != 'abort') reply(process, c); };
    for (final line in rows) {
      final row = jsonDecode(line) as Map<String, dynamic>;
      if (row['raw'] is! String) continue;
      final frame = jsonDecode(row['raw'] as String) as Map<String, dynamic>;
      if (row['phase'] == 'send' && frame['type'] == 'abort') {
        await expectLater(abortChatRun(sessions, reducer), throwsA(isA<RpcException>()));
        process.receive = (c) => reply(process, c, success: c['type'] != 'abort');
        await expectLater(abortChatRun(sessions, reducer), throwsA(isA<AbortRejectedException>()));
      } else if (row['phase'] == 'line' && frame['type'] != 'response') {
        if (frame['type'] == 'agent_settled') {
          final cards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
          expect(cards.length, 3); expect(cards.every((b) => !b.aborted), isTrue);
        }
        process.emit(frame); await tick(2);
      }
    }
  });

}
