import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/chat_page.dart' show abortChatRun;
import 'package:pipocket/chat_reducer.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/session_manager.dart';
import '__APP_URI__/test/runtime/engine_lifecycle_test.dart' show Native;
import '__APP_URI__/test/runtime/session_runtime_test.dart' show Workspaces;
import '__APP_URI__/test/runtime/settings_override.dart' show skipSettingsTransaction;

class RunClock {
  final Stopwatch sw = Stopwatch();
  int? firstChunkMs, firstLineMs;
}

class ProbeStartup extends EngineStartupIo {
  ProbeStartup(this.root, this.cli);
  final Directory root;
  final String cli;
  @override
  Future<Directory> supportDir() async => root;
  @override
  Future<File> piCli() async => File(cli);
  @override
  Future<File> npmCli() async => File(root.path + '/absent-npm.js');
  @override
  Future<void> prepareSettingsRuntime() async {}
  @override
  Future<void> ensureLibs() async {}
  @override
  Future<void> extractNpm() async {}
}

class WireCounters {
  WireCounters(this.clock);
  final RunClock clock;
  int bytes = 0, chunks = 0, frames = 0, currentLine = 0, maxLine = 0;
  bool capturing = true;
  final BytesBuilder raw = BytesBuilder(copy: false);
  void add(List<int> chunk) {
    if (!capturing) return;
    bytes += chunk.length;
    chunks++;
    raw.add(chunk);
    for (final byte in chunk) {
      if (byte == 10) {
        frames++;
        if (clock.firstLineMs == null) clock.firstLineMs = clock.sw.elapsedMilliseconds;
        if (currentLine > maxLine) maxLine = currentLine;
        currentLine = 0;
      } else {
        currentLine++;
      }
    }
    if (clock.firstChunkMs == null) clock.firstChunkMs = clock.sw.elapsedMilliseconds;
  }
  Map<String, dynamic> stats() => <String, dynamic>{'bytes': bytes, 'chunks': chunks, 'frames': frames, 'maxLineBytes': maxLine};
}

class ObservedProcess implements Process {
  ObservedProcess(this.inner, this.wire);
  final Process inner;
  final WireCounters wire;
  @override
  IOSink get stdin => inner.stdin;
  @override
  Stream<List<int>> get stdout => inner.stdout.map((chunk) { wire.add(chunk); return chunk; });
  @override
  Stream<List<int>> get stderr => inner.stderr;
  @override
  Future<int> get exitCode => inner.exitCode;
  @override
  int get pid => inner.pid;
  @override
  bool kill([ProcessSignal signal = ProcessSignal.sigterm]) => inner.kill(signal);
}

class ProbeLauncher extends EngineProcessLauncher {
  ProbeLauncher(this.config, this.wire);
  final Map<String, dynamic> config;
  final WireCounters wire;
  final List<Process> processes = <Process>[];
  int starts = 0;
  @override
  Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final clean = <String, String>{...environment};
    clean.removeWhere((key, _) => ['API_KEY', 'TOKEN', 'SECRET', 'CREDENTIAL']
        .any((word) => key.toUpperCase().contains(word)));
    clean['C1_MULTI_IMAGE'] = config['image'] as String;
    clean['PI_SKIP_VERSION_CHECK'] = '1';
    final process = await Process.start(config['node'] as String, <String>[
      ...arguments,
      '--no-session', '--no-extensions', '--no-skills', '--no-prompt-templates',
      '-e', config['extension'] as String,
      '--provider', 'probe-c1-r2', '--model', 'c1-r2', '--thinking', 'off',
    ], workingDirectory: workingDirectory, environment: clean, includeParentEnvironment: false);
    starts++;
    processes.add(process);
    return ObservedProcess(process, wire);
  }
}

class RoundWatch {
  final Completer<void> settled = Completer<void>();
  final Map<String, int> eventCounts = <String, int>{};
  final Map<String, Map<String, dynamic>> toolStages = <String, Map<String, dynamic>>{};
  final List<Map<String, dynamic>> terminalTextStats = <Map<String, dynamic>>[];
  final List<String> consumerErrors = <String>[];
  int? firstEventMs, firstAssistantMs, firstImageMs, settledMs;
  int argsGrowthEvents = 0, argsFinalLength = 0;
  bool promptSuccess = false;
  Map<String, dynamic> wire = <String, dynamic>{};
  List<Map<String, dynamic>> cards = <Map<String, dynamic>>[];
}

class Scenario {
  Scenario(this.name, this.config, this.results);
  final String name;
  final Map<String, dynamic> config;
  final List<Map<String, dynamic>> results;
  late Directory support, workspace;
  late RunClock clock;
  late WireCounters wire;
  late ProbeLauncher launcher;
  late EngineService engine;
  late SessionManager sessions;
  late ChatReducer reducer;
  late Object consumer;
  StreamSubscription<Map<String, dynamic>>? subscription;
  RoundWatch? active;
  final List<Map<String, dynamic>> rounds = <Map<String, dynamic>>[];
  final List<Map<String, dynamic>> observations = <Map<String, dynamic>>[];
  int reduceMicros = 0, maxReduceMicros = 0;

  Future<void> start() async {
    support = Directory((config['support'] as String) + '/' + name)..createSync(recursive: true);
    workspace = Directory((config['workspace'] as String) + '/' + name)..createSync(recursive: true);
    File(support.path + '/libnode.so').writeAsStringSync('test native boundary; launcher uses actual Node');
    clock = RunClock();
    wire = WireCounters(clock);
    launcher = ProbeLauncher(config, wire);
    engine = EngineService(
      settingsTransactionOverride: skipSettingsTransaction,
      launcher: launcher,
      startupIo: ProbeStartup(support, config['cli'] as String),
      platform: Native(support),
    );
    engine.cwdOverride = workspace.path;
    sessions = SessionManager(service: engine, workspace: Workspaces(support));
    reducer = ChatReducer();
    consumer = sessions.attachConsumer();
    subscription = engine.events.listen(_onEvent);
    await engine.start();
    final ready = await engine.rpc(<String, dynamic>{'type': 'get_state'}, timeout: const Duration(seconds: 60));
    if (ready['success'] != true) throw StateError('engine start: get_state failed');
  }

  void _onEvent(Map<String, dynamic> event) {
    final watch = active;
    final type = event['type'].toString();
    final t = clock.sw.elapsedMilliseconds;
    if (watch != null) {
      watch.eventCounts[type] = (watch.eventCounts[type] ?? 0) + 1;
      if (watch.firstEventMs == null && type != 'response') watch.firstEventMs = t;
      final id = event['toolCallId'];
      if (type.startsWith('tool_execution_') && id is String) {
        final stage = watch.toolStages.putIfAbsent(id, () => <String, dynamic>{'id': id});
        if (type == 'tool_execution_start') stage['startMs'] ??= t;
        if (type == 'tool_execution_update') {
          stage['updateMs'] ??= t;
          stage['updateCount'] = (stage['updateCount'] as int? ?? 0) + 1;
        }
        if (type == 'tool_execution_end') stage['endMs'] = t;
      }
      final message = event['message'];
      if (type == 'message_update' && message is Map && watch.firstAssistantMs == null && message['role'] == 'assistant') {
        watch.firstAssistantMs = t;
      }
      if (type == 'tool_execution_end' ||
          (type == 'message_end' && message is Map && message['role'] == 'toolResult')) {
        final result = type == 'tool_execution_end' ? event['result'] : message;
        final content = result is Map ? result['content'] : null;
        final texts = content is List
            ? content.whereType<Map>().where((block) => block['type'] == 'text').map((block) => (block['text'] ?? '').toString()).toList()
            : <String>[];
        final combined = texts.join();
        final tid = event['toolCallId'] ?? (message is Map ? message['toolCallId'] : null);
        watch.terminalTextStats.add(<String, dynamic>{
          'type': type, 'toolCallId': tid,
          'textBlockLengths': texts.map((text) => text.length).toList(),
          'combinedCharacters': combined.length,
          'imageNotePrefixMatched': texts.length == 2 && texts.last.startsWith('[Image: original '),
        });
      }
    }
    final timing = Stopwatch()..start();
    try {
      sessions.consumeRunEvent(event, consumer, () => reducer.handleEvent(event));
    } catch (error) {
      if (watch != null) watch.consumerErrors.add(type + ':' + error.runtimeType.toString());
    } finally {
      timing.stop();
      reduceMicros += timing.elapsedMicroseconds;
      if (timing.elapsedMicroseconds > maxReduceMicros) maxReduceMicros = timing.elapsedMicroseconds;
    }
    if (watch == null) return;
    cardsSnapshot().forEach((card) {
      if ((card['images'] as int) > 0 && watch.firstImageMs == null) watch.firstImageMs = t;
    });
    final cardA = cardsSnapshot().where((card) => (card['id'] as String).endsWith('-A')).toList();
    if (cardA.isNotEmpty) {
      final length = cardA.first['args'] as int;
      if (length > watch.argsFinalLength) {
        watch.argsGrowthEvents++;
        watch.argsFinalLength = length;
      }
    }
    if (type == 'agent_settled' && !watch.settled.isCompleted) {
      watch.settledMs = t;
      watch.settled.complete();
    }
  }

  List<Map<String, dynamic>> cardsSnapshot() => reducer.msgs
      .expand((message) => message.blocks)
      .where((block) => block.kind == 'tool')
      .map((block) => <String, dynamic>{
            'id': block.id,
            'toolName': block.toolName,
            'args': block.args.length,
            'output': block.output,
            'outputChars': block.output.length,
            'images': block.images.length,
            'running': block.runningTool,
            'error': block.isError,
            'aborted': block.aborted,
          })
      .toList();

  Future<RoundWatch> begin(String message) async {
    final watch = RoundWatch();
    active = watch;
    clock.sw.reset();
    clock.sw.start();
    final bytesBefore = wire.bytes;
    final framesBefore = wire.frames;
    final reply = await sessions.runPrompt(<String, dynamic>{'type': 'prompt', 'message': message},
        timeout: const Duration(seconds: 60));
    watch.promptSuccess = reply['success'] == true;
    watch.wire = <String, dynamic>{'bytes': wire.bytes - bytesBefore, 'frames': wire.frames - framesBefore};
    return watch;
  }

  Future<RoundWatch> finish(RoundWatch watch, {int timeoutSeconds = 120}) async {
    await watch.settled.future.timeout(Duration(seconds: timeoutSeconds));
    await Future<void>.delayed(const Duration(milliseconds: 400));
    watch.cards = cardsSnapshot();
    final summary = <String, dynamic>{
      'eventCounts': watch.eventCounts,
      'toolStages': watch.toolStages,
      'stageTimingsMs': <String, dynamic>{
        'firstWireChunk': clock.firstChunkMs,
        'firstWireFrame': clock.firstLineMs,
        'firstAgentEvent': watch.firstEventMs,
        'firstAssistantUpdate': watch.firstAssistantMs,
        'firstImageHeld': watch.firstImageMs,
        'agentSettled': watch.settledMs,
      },
      'argsPipeline': <String, dynamic>{'growthEvents': watch.argsGrowthEvents, 'finalLength': watch.argsFinalLength},
      'wire': watch.wire,
      'consumerErrors': watch.consumerErrors,
      'terminalTextStats': watch.terminalTextStats,
      'cards': watch.cards,
      'hasRunBarrier': engine.hasRunBarrier,
      'runUnknown': engine.runUnknown,
    };
    rounds.add(<String, dynamic>{'round': messageLabel, 'summary': summary});
    active = null;
    return watch;
  }

  String messageLabel = '';

  Future<bool> waitFor(bool Function() condition, {int timeoutMillis = 20000}) async {
    final sw = Stopwatch()..start();
    while (sw.elapsedMilliseconds < timeoutMillis) {
      if (condition()) return true;
      await Future<void>.delayed(const Duration(milliseconds: 50));
    }
    return condition();
  }

  Map<String, dynamic> processEvidence() => <String, dynamic>{
        'starts': launcher.starts,
        'pids': launcher.processes.map((p) => p.pid).toList(),
        'engineStatus': engine.status.value.name,
        'isRunning': engine.isRunning,
        'hasRunBarrier': engine.hasRunBarrier,
        'runUnknown': engine.runUnknown,
        'pendingForegroundResume': engine.pendingForegroundResume,
        'engineActiveMarker': File(support.path + '/engine_active').existsSync(),
        'supportFiles': support.existsSync() ? support.listSync().map((entry) => entry.uri.pathSegments.last).toList() : <String>[],
      };

  Future<int> refreshFromEntries() async {
    final ticket = sessions.captureRead();
    if (ticket == null) return -1;
    final hist = await sessions.readRpc(ticket, <String, dynamic>{'type': 'get_entries'}, timeout: const Duration(seconds: 15));
    final data = hist['data'];
    final entries = data is Map && data['entries'] is List ? data['entries'] as List : const <dynamic>[];
    reducer.reset();
    for (final entry in entries) {
      if (entry is Map && entry['type'] == 'message') {
        reducer.absorbMessage((entry['message'] as Map?)?.cast<String, dynamic>(), notifyFailure: true);
      }
    }
    return entries.length;
  }

  Future<void> close() async {
    try {
      await subscription?.cancel();
      sessions.detachConsumer(consumer);
    } catch (_) {}
    try {
      await engine.stop().timeout(const Duration(seconds: 12));
    } catch (_) {}
    for (final process in launcher.processes) {
      try { process.kill(ProcessSignal.sigkill); } catch (_) {}
    }
    for (final process in launcher.processes) {
      try { await process.exitCode.timeout(const Duration(seconds: 5)); } catch (_) {}
    }
  }
}

bool finalMarkerOk(Map<String, dynamic> card) {
  final id = card['id'] as String;
  final label = id.substring(id.length - 1);
  final output = card['output'] as String;
  return output.contains('FINAL-' + label) && !output.contains('partial-');
}

bool onlyOwnFinal(Map<String, dynamic> card) {
  final id = card['id'] as String;
  final label = id.substring(id.length - 1);
  final output = card['output'] as String;
  return ['A', 'B', 'C'].where((other) => other != label).every((other) => !output.contains('FINAL-' + other));
}

bool hasPartial(Map<String, dynamic> card, String label) =>
    (card['output'] as String).contains('partial-' + label + '-3');

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final config = jsonDecode(File(Platform.environment['C3_PIPELINE_CONFIG'] as String).readAsStringSync()) as Map<String, dynamic>;
  final results = <Map<String, dynamic>>[];

  Future<void> scenario(String name, Future<void> Function(Scenario) body) async {
    final s = Scenario(name, config, results);
    final record = <String, dynamic>{'scenario': name, 'ok': false};
    try {
      await s.start();
      await body(s);
      record['ok'] = true;
    } catch (error, stack) {
      record['error'] = error.toString();
      record['stackFirst'] = stack.toString().split('\n').first;
      rethrow;
    } finally {
      record['process'] = s.processEvidence();
      record['rounds'] = s.rounds;
      record['observations'] = s.observations;
      record['reduceMicros'] = s.reduceMicros;
      record['maxReduceMicros'] = s.maxReduceMicros;
      try {
        File((config['rawRoot'] as String) + '/' + name + '.wire.jsonl').writeAsBytesSync(s.wire.raw.takeBytes());
      } catch (_) {}
      results.add(record);
      File(config['result'] as String).writeAsStringSync(jsonEncode(<String, dynamic>{'scenarios': results}));
      await s.close();
    }
  }

  test('server disconnect then new success round', () async {
    await scenario('interrupt-disconnect', (s) async {
      final first = await (() async {
        s.messageLabel = 'interrupt';
        final watch = await s.begin('C1R2 interrupt');
        await s.finish(watch, timeoutSeconds: 90);
        return watch;
      })();
      final firstCards = s.cardsSnapshot();
      s.observations.add(<String, dynamic>{
        'phase': 'after-interrupt',
        'cards': firstCards,
        'hasRunBarrier': s.engine.hasRunBarrier,
        'runUnknown': s.engine.runUnknown,
        'isRunning': s.engine.isRunning,
        'terminalEvents': first.eventCounts,
      });
      expect(s.engine.hasRunBarrier, isFalse);
      expect(firstCards.where((card) => card['running'] == true).length, 0);
      expect(s.engine.isRunning, isTrue);
      final second = await (() async {
        s.messageLabel = 'success-after-interrupt';
        final watch = await s.begin('C1R2 success');
        await s.finish(watch, timeoutSeconds: 120);
        return watch;
      })();
      final all = s.cardsSnapshot();
      final firstIds = firstCards.map((card) => card['id']).toSet();
      final fresh = all.where((card) => !firstIds.contains(card['id'])).toList();
      s.observations.add(<String, dynamic>{
        'phase': 'after-success',
        'freshCards': fresh,
        'allCardCount': all.length,
        'eventCounts': second.eventCounts,
      });
      expect(fresh.length, 3);
      expect(fresh.every((card) => card['images'] == 1), isTrue);
      expect(fresh.every(finalMarkerOk), isTrue);
      expect(fresh.every(onlyOwnFinal), isTrue);
      for (final old in firstCards) {
        final current = all.where((card) => card['id'] == old['id']).toList();
        expect(current.length, 1);
        expect(current.first['output'], old['output']);
      }
    });
  }, timeout: const Timeout(Duration(minutes: 5)));

  test('bottom stop abort keeps three associated cards', () async {
    await scenario('bottom-stop-abort', (s) async {
      s.messageLabel = 'abort';
      final watch = await s.begin('C1R2 abort');
      final running = await s.waitFor(() {
        final cards = s.cardsSnapshot();
        return cards.length >= 3 &&
            cards.every((card) => card['running'] == true && (card['images'] as int) > 0);
      }, timeoutMillis: 45000);
      s.observations.add(<String, dynamic>{'phase': 'before-stop', 'runningReached': running, 'cards': s.cardsSnapshot()});
      expect(running, isTrue);
      final beforeStop = s.cardsSnapshot();
      final abortReply = await abortChatRun(s.sessions, s.reducer);
      expect(abortReply['success'], isTrue);
      await s.finish(watch, timeoutSeconds: 90);
      final afterStop = s.cardsSnapshot();
      final ids = afterStop.map((card) => card['id']).toList();
      s.observations.add(<String, dynamic>{
        'phase': 'after-stop',
        'cards': afterStop,
        'hasRunBarrier': s.engine.hasRunBarrier,
        'engineRunning': s.engine.isRunning,
        'abortEventCounts': watch.eventCounts,
      });
      expect(afterStop.length, 3);
      for (final label in ['A', 'B', 'C']) {
        final card = afterStop.where((item) => (item['id'] as String).endsWith('-' + label)).toList();
        expect(card.length, 1);
        expect((card.first['output'] as String).contains('partial-' + label), isTrue);
        expect(card.first['images'], 1);
        expect(card.first['aborted'], isFalse);
        expect(card.first['error'], isTrue);
      }
      expect(s.engine.hasRunBarrier, isFalse);
      expect(s.engine.isRunning, isTrue);
      s.messageLabel = 'success-after-abort';
      final successWatch = await s.begin('C1R2 success');
      await s.finish(successWatch, timeoutSeconds: 120);
      final all = s.cardsSnapshot();
      final fresh = all.where((card) => !ids.contains(card['id'])).toList();
      s.observations.add(<String, dynamic>{'phase': 'after-success', 'freshCards': fresh});
      expect(fresh.length, 3);
      expect(fresh.every(finalMarkerOk), isTrue);
      expect(fresh.every(onlyOwnFinal), isTrue);
      for (final old in afterStop) {
        final current = all.where((card) => card['id'] == old['id']).toList();
        expect(current.first['output'], old['output']);
        expect(current.first['images'], old['images']);
      }
    });
  }, timeout: const Timeout(Duration(minutes: 5)));

  test('explicit engine stop mid-large, restart, stale frame rejected', () async {
    await scenario('stop-restart-stale', (s) async {
      s.messageLabel = 'large-before-stop';
      final watch = await s.begin('C1R2 large');
      final started = await s.waitFor(() {
        final cards = s.cardsSnapshot();
        return cards.length >= 3 && cards.every((card) => card['running'] == true);
      }, timeoutMillis: 30000);
      expect(started, isTrue);
      final pidBefore = s.launcher.processes.last.pid;
      final cardsBefore = s.cardsSnapshot();
      await s.engine.stop();
      await Future<void>.delayed(const Duration(milliseconds: 500));
      final cardsStopped = s.cardsSnapshot();
      s.observations.add(<String, dynamic>{
        'phase': 'stopped-mid-large',
        'pidBefore': pidBefore,
        'engineRunningAfterStop': s.engine.isRunning,
        'statusAfterStop': s.engine.status.value.name,
        'cardsBefore': cardsBefore,
        'cardsStopped': cardsStopped,
        'engineActiveMarker': File(s.support.path + '/engine_active').existsSync(),
        'eventsBeforeStop': watch.eventCounts,
      });
      expect(s.engine.isRunning, isFalse);
      expect(s.engine.status.value.name, 'stopped');
      expect(cardsStopped.length, 3);
      for (final old in cardsBefore) {
        final current = cardsStopped.where((card) => card['id'] == old['id']).toList();
        expect(current.first['output'], old['output']);
        expect(current.first['running'], old['running']);
      }
      await s.engine.start();
      final pidAfter = s.launcher.processes.last.pid;
      expect(pidAfter, isNot(pidBefore));
      expect(s.engine.isRunning, isTrue);
      final entryCount = await s.refreshFromEntries();
      final cardsAfterPageRefresh = s.cardsSnapshot();
      s.observations.add(<String, dynamic>{
        'phase': 'after-page-refresh',
        'entryCount': entryCount,
        'cardsAfterPageRefresh': cardsAfterPageRefresh,
        'note': 'mirrors ChatPage._refreshState: get_entries then ChatReducer.reset()/absorbMessage; the fixture engine runs --no-session so the fresh process has no persisted entries',
      });
      final token = s.engine.sessionToken;
      final EngineEventStamp staleStamp = (seq: 1, generationId: (token.generationId ?? 0) - 1, stopIntent: token.stopIntent);
      var reduced = false;
      final staleConsumed = s.sessions.consumeRunEvent(<String, dynamic>{
        'type': 'tool_execution_update',
        'toolCallId': cardsBefore.isEmpty ? 'stale' : cardsBefore.first['id'],
        'args': 'stale-generation-frame',
        '_pipocket': staleStamp,
      }, s.consumer, () { reduced = true; return true; });
      expect(staleConsumed, isNull);
      expect(reduced, isFalse);
      final cardsAfterStale = s.cardsSnapshot();
      expect(cardsAfterStale.length, cardsAfterPageRefresh.length);
      s.messageLabel = 'success-after-restart';
      final successWatch = await s.begin('C1R2 success');
      await s.finish(successWatch, timeoutSeconds: 120);
      final all = s.cardsSnapshot();
      final oldIds = cardsBefore.map((card) => card['id']).toSet();
      final fresh = all.where((card) => !oldIds.contains(card['id'])).toList();
      expect(all.length, 3);
      expect(all.map((card) => card['id']).toSet().length, 3);
      s.observations.add(<String, dynamic>{
        'phase': 'after-restart-success',
        'pids': s.launcher.processes.map((process) => process.pid).toList(),
        'pidBefore': pidBefore,
        'pidAfterRestart': pidAfter,
        'staleStamp': <String, dynamic>{'seq': staleStamp.seq, 'generationId': staleStamp.generationId, 'stopIntent': staleStamp.stopIntent},
        'currentGenerationId': token.generationId,
        'staleConsumed': staleConsumed,
        'staleReduceCalled': reduced,
        'freshCards': fresh,
        'engineActiveMarker': File(s.support.path + '/engine_active').existsSync(),
      });
      expect(fresh.length, 3);
      expect(fresh.every(finalMarkerOk), isTrue);
      expect(fresh.every(onlyOwnFinal), isTrue);
      expect(File(s.support.path + '/engine_active').existsSync(), isTrue);
    });
  }, timeout: const Timeout(Duration(minutes: 5)));

  test('background crash defers then foreground resume', () async {
    await scenario('background-resume', (s) async {
      s.messageLabel = 'success-before-background';
      final first = await s.begin('C1R2 success');
      await s.finish(first, timeoutSeconds: 120);
      final cardsBefore = s.cardsSnapshot();
      expect(cardsBefore.length, 3);
      final pidBefore = s.launcher.processes.last.pid;
      await s.engine.setAppForeground(false);
      s.launcher.processes.last.kill(ProcessSignal.sigkill);
      final deferred = await s.waitFor(() => s.engine.pendingForegroundResume, timeoutMillis: 15000);
      s.observations.add(<String, dynamic>{
        'phase': 'background-crash',
        'deferred': deferred,
        'pendingForegroundResume': s.engine.pendingForegroundResume,
        'starts': s.launcher.starts,
        'status': s.engine.status.value.name,
        'engineActiveMarker': File(s.support.path + '/engine_active').existsSync(),
      });
      expect(deferred, isTrue);
      expect(s.launcher.starts, 1);
      await s.engine.setAppForeground(true);
      final resumed = await s.waitFor(() => s.engine.isRunning, timeoutMillis: 30000);
      s.observations.add(<String, dynamic>{
        'phase': 'foreground-resume',
        'resumed': resumed,
        'starts': s.launcher.starts,
        'pendingForegroundResume': s.engine.pendingForegroundResume,
        'pids': s.launcher.processes.map((process) => process.pid).toList(),
        'engineActiveMarker': File(s.support.path + '/engine_active').existsSync(),
      });
      expect(resumed, isTrue);
      expect(s.engine.pendingForegroundResume, isFalse);
      expect(s.launcher.starts, 2);
      expect(s.launcher.processes.last.pid, isNot(pidBefore));
      final entryCount = await s.refreshFromEntries();
      final cardsAfterRefresh = s.cardsSnapshot();
      s.observations.add(<String, dynamic>{
        'phase': 'after-resume-page-refresh',
        'entryCount': entryCount,
        'cardsAfterPageRefresh': cardsAfterRefresh,
        'note': 'mirrors ChatPage._refreshState after the engine generation change; the fixture engine runs --no-session',
      });
      s.messageLabel = 'success-after-resume';
      final second = await s.begin('C1R2 success');
      await s.finish(second, timeoutSeconds: 120);
      final all = s.cardsSnapshot();
      final oldIds = cardsBefore.map((card) => card['id']).toSet();
      final fresh = all.where((card) => !oldIds.contains(card['id'])).toList();
      s.observations.add(<String, dynamic>{'phase': 'after-resume-success', 'freshCards': fresh, 'allCards': all});
      expect(all.length, 3);
      expect(all.map((card) => card['id']).toSet().length, 3);
      expect(fresh.length, 3);
      expect(fresh.every(finalMarkerOk), isTrue);
      expect(fresh.every(onlyOwnFinal), isTrue);
      for (final old in cardsAfterRefresh) {
        final current = all.where((card) => card['id'] == old['id']).toList();
        expect(current, isEmpty);
      }
    });
  }, timeout: const Timeout(Duration(minutes: 5)));
}
