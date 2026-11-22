import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/chat_reducer.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/session_manager.dart';
import '__APP_URI__/test/runtime/engine_lifecycle_test.dart' show Native;
import '__APP_URI__/test/runtime/session_runtime_test.dart' show Workspaces;
import '__APP_URI__/test/runtime/settings_override.dart' show skipSettingsTransaction;

class RunClock {
  final Stopwatch sw = Stopwatch();
  int? firstChunkMs, firstLineMs, firstEventMs, firstAssistantMs;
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
  bool capturing = false;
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
  void reset() {
    bytes = 0; chunks = 0; frames = 0; currentLine = 0; maxLine = 0; raw.clear();
  }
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
    return ObservedProcess(process, wire);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('real Node large RPC reaches SessionManager and ChatReducer', () async {
    final config = jsonDecode(File(Platform.environment['C3_PIPELINE_CONFIG'] as String).readAsStringSync()) as Map<String, dynamic>;
    final support = Directory(config['support'] as String)..createSync(recursive: true);
    final workspace = Directory(config['workspace'] as String)..createSync(recursive: true);
    File(support.path + '/libnode.so').writeAsStringSync('test native boundary; launcher uses actual Node');
    final clock = RunClock();
    final wire = WireCounters(clock);
    final engine = EngineService(
      settingsTransactionOverride: skipSettingsTransaction,
      launcher: ProbeLauncher(config, wire),
      startupIo: ProbeStartup(support, config['cli'] as String),
      platform: Native(support),
    );
    engine.cwdOverride = workspace.path;
    final sessions = SessionManager(service: engine, workspace: Workspaces(support));
    final reducer = ChatReducer();
    final consumer = sessions.attachConsumer();
    final settled = Completer<void>();
    final eventCounts = <String, int>{};
    final terminalTextStats = <Map<String, dynamic>>[];
    final authoritative = <String, String>{};
    final toolStages = <String, Map<String, dynamic>>{};
    final cardsSeen = <String>{};
    final errors = <String>[];
    var reduceMicros = 0, maxReduceMicros = 0;
    var argsGrowthEvents = 0, argsFirstDeltaMs, argsCompleteMs, argsFinalLength = 0;
    var imageUpdateEvents = 0, firstImageMs;
    int? settledMs;
    var eventsAfterSettled = 0, toolEventsAfterSettled = 0;
    var promptSuccess = false, settledReached = false, finalText = false;
    List<ChatBlock> toolCards() => reducer.msgs
        .expand((message) => message.blocks)
        .where((block) => block.kind == 'tool')
        .toList();
    final subscription = engine.events.listen((event) {
      final type = event['type'].toString();
      final t = clock.sw.elapsedMilliseconds;
      eventCounts[type] = (eventCounts[type] ?? 0) + 1;
      if (clock.firstEventMs == null && type != 'response') clock.firstEventMs = t;
      if (settled.isCompleted) {
        eventsAfterSettled++;
        if (type.startsWith('tool_') || type == 'message_update' || type == 'message_end') {
          toolEventsAfterSettled++;
        }
      }
      final id = event['toolCallId'];
      if (type.startsWith('tool_execution_') && id is String) {
        final stage = toolStages.putIfAbsent(id, () => <String, dynamic>{'id': id});
        if (type == 'tool_execution_start') stage['startMs'] ??= t;
        if (type == 'tool_execution_update') {
          stage['updateMs'] ??= t;
          stage['updateCount'] = (stage['updateCount'] as int? ?? 0) + 1;
        }
        if (type == 'tool_execution_end') stage['endMs'] = t;
      }
      final message = event['message'];
      if (type == 'message_update' && message is Map && clock.firstAssistantMs == null) {
        if (message['role'] == 'assistant') clock.firstAssistantMs = t;
      }
      if (type == 'tool_execution_end' ||
          (type == 'message_end' && message is Map && message['role'] == 'toolResult')) {
        final result = type == 'tool_execution_end' ? event['result'] : message;
        final content = result is Map ? result['content'] : null;
        final texts = content is List
            ? content
                .whereType<Map>()
                .where((block) => block['type'] == 'text')
                .map((block) => (block['text'] ?? '').toString())
                .toList()
            : <String>[];
        final combined = texts.join();
        final tid = event['toolCallId'] ?? (message is Map ? message['toolCallId'] : null);
        if (type == 'tool_execution_end' && tid is String) authoritative[tid] = combined;
        terminalTextStats.add(<String, dynamic>{
          'type': type,
          'toolCallId': tid,
          'textBlockLengths': texts.map((text) => text.length).toList(),
          'combinedCharacters': combined.length,
          'finalMarkers': <String>[for (final label in ['A', 'B', 'C']) if (combined.contains('FINAL-' + label)) label],
          'partialMarker': combined.contains('partial-'),
          'imageNotePrefixMatched': texts.length == 2 && texts.last.startsWith('[Image: original '),
        });
      }
      final timing = Stopwatch()..start();
      try {
        sessions.consumeRunEvent(event, consumer, () => reducer.handleEvent(event));
        if (type == 'agent_settled' && !settled.isCompleted) {
          settledMs = t;
          settled.complete();
        }
      } catch (error) {
        errors.add(error.runtimeType.toString());
        if (!settled.isCompleted) settled.completeError(StateError('pipeline consumer failed'));
      } finally {
        timing.stop();
        reduceMicros += timing.elapsedMicroseconds;
        if (timing.elapsedMicroseconds > maxReduceMicros) maxReduceMicros = timing.elapsedMicroseconds;
      }
      final cards = toolCards();
      for (final card in cards) {
        if (card.images.isNotEmpty && firstImageMs == null) firstImageMs = t;
        if (card.images.isNotEmpty) imageUpdateEvents++;
        cardsSeen.add(card.id);
        if (card.id.endsWith('-A')) {
          final length = card.args.length;
          if (length > argsFinalLength) {
            argsGrowthEvents++;
            argsFirstDeltaMs ??= t;
            argsFinalLength = length;
            if (length >= 512000 && argsCompleteMs == null) argsCompleteMs = t;
          }
        }
      }
    });
    Map<String, dynamic>? report;
    try {
      await engine.start();
      final ready = await engine.rpc(<String, dynamic>{'type': 'get_state'}, timeout: const Duration(seconds: 60));
      if (ready['success'] != true) throw StateError('actual CLI did not answer get_state');
      clock.sw.reset();
      clock.sw.start();
      wire.reset();
      wire.capturing = true;
      final reply = await sessions.runPrompt(<String, dynamic>{'type': 'prompt', 'message': 'C1R2 large'},
          timeout: const Duration(seconds: 60));
      promptSuccess = reply['success'] == true;
      await settled.future.timeout(const Duration(seconds: 120));
      settledReached = true;
      await Future<void>.delayed(const Duration(milliseconds: 400));
      final cards = toolCards();
      final finalMessage = reducer.msgs
          .expand((message) => message.blocks)
          .any((block) => block.kind == 'text' && block.text.contains('C1 final large'));
      finalText = finalMessage;
      report = <String, dynamic>{
        'scope': 'FINAL16 source app; real local Node pi1.5.0 asset16 owned by EngineService; real stdin/stdout JSONL -> EngineService parser -> SessionManager consumer -> ChatReducer tool cards; no widget/layout/device claim here',
        'prompt': 'C1R2 large',
        'promptSuccess': promptSuccess,
        'settledReached': settledReached,
        'finalAssistantObserved': finalText,
        'eventCounts': eventCounts,
        'wire': <String, dynamic>{
          'bytes': wire.bytes,
          'chunks': wire.chunks,
          'frames': wire.frames,
          'maxLineBytes': wire.maxLine,
          'rawWireFile': config['rawWire'],
        },
        'stageTimingsMs': <String, dynamic>{
          'firstWireChunk': clock.firstChunkMs,
          'firstWireFrame': clock.firstLineMs,
          'firstAgentEvent': clock.firstEventMs,
          'firstAssistantUpdate': clock.firstAssistantMs,
          'argsFirstDelta': argsFirstDeltaMs,
          'args512000Reached': argsCompleteMs,
          'firstToolExecutionStart': toolStages.values
              .map((stage) => stage['startMs'])
              .whereType<int>()
              .fold<int?>(null, (a, b) => a == null || b < a ? b : a),
          'agentSettled': settledMs,
          'imageHeldFirstSeen': firstImageMs,
        },
        'argsPipeline': <String, dynamic>{
          'growthEvents': argsGrowthEvents,
          'finalLength': argsFinalLength,
          'deltaCompleteAtMs': argsCompleteMs,
        },
        'imagePipeline': <String, dynamic>{
          'cardImageUpdateSightings': imageUpdateEvents,
          'cardsWithImages': cards.where((card) => card.images.isNotEmpty).length,
        },
        'toolStages': toolStages,
        'reduceMicros': reduceMicros,
        'maxReduceMicros': maxReduceMicros,
        'consumerErrors': errors,
        'terminalTextStats': terminalTextStats,
        'lateAfterSettled': <String, dynamic>{
          'events': eventsAfterSettled,
          'toolOrMessageEvents': toolEventsAfterSettled,
        },
        'runBarrier': engine.hasRunBarrier,
        'runUnknown': engine.runUnknown,
        'cards': cards.map((card) => <String, dynamic>{
          'id': card.id,
          'running': card.runningTool,
          'error': card.isError,
          'aborted': card.aborted,
          'argumentCharacters': card.args.length,
          'imageCount': card.images.length,
          'outputCharacters': card.output.length,
          'authoritativeToolOutputMatched': card.output == authoritative[card.id],
          'finalMarkerPresent': card.output.contains('FINAL-' + card.id.substring(card.id.length - 1)),
          'otherFinalMarkersPresent': ['A', 'B', 'C']
              .where((label) => label != card.id.substring(card.id.length - 1))
              .any((label) => card.output.contains('FINAL-' + label)),
          'partialMarkerPresent': card.output.contains('partial-'),
        }).toList(),
        'rawFramesArchived': true,
      };
      File(config['result'] as String).writeAsStringSync(jsonEncode(report));
      expect(promptSuccess, isTrue);
      expect(eventCounts['tool_execution_end'], 3);
      expect(eventCounts['agent_settled'], 1);
      expect(cards.length, 3);
      expect(cards.every((card) => !card.runningTool && !card.isError && !card.aborted && card.images.length == 1), isTrue);
      expect(authoritative.length, 3);
      expect(cards.every((card) => card.output == authoritative[card.id]), isTrue);
      expect(cards.every((card) => card.output.contains('FINAL-' + card.id.substring(card.id.length - 1)) && !card.output.contains('partial-')), isTrue);
      expect(cards.every((card) => ['A', 'B', 'C']
          .where((label) => label != card.id.substring(card.id.length - 1))
          .every((label) => !card.output.contains('FINAL-' + label))), isTrue);
      expect(terminalTextStats.every((row) => row['imageNotePrefixMatched'] == true), isTrue);
      expect(cards.any((card) => card.args.length >= 512000), isTrue);
      expect(finalText, isTrue);
      expect(engine.hasRunBarrier, isFalse);
      expect(engine.runUnknown, isFalse);
      expect(errors, isEmpty);
      expect(toolEventsAfterSettled, 0);
      expect(clock.firstLineMs, isNotNull);
      expect(argsCompleteMs, isNotNull);
    } finally {
      if (report == null) {
        File(config['result'] as String).writeAsStringSync(jsonEncode(<String, dynamic>{
          'scope': 'real local pipeline, incomplete',
          'promptSuccess': promptSuccess,
          'settledReached': settledReached,
          'eventCounts': eventCounts,
          'toolStages': toolStages,
          'wireBytes': wire.bytes,
          'wireFrames': wire.frames,
          'consumerErrors': errors,
        }));
      }
      try {
        File(config['rawWire'] as String).writeAsBytesSync(wire.raw.takeBytes());
      } catch (_) {}
      await subscription.cancel();
      sessions.detachConsumer(consumer);
      try {
        await engine.stop().timeout(const Duration(seconds: 30));
      } catch (_) {}
    }
  }, timeout: const Timeout(Duration(minutes: 6)));
}
