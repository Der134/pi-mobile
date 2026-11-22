/// DS3 correlation harness (derived from lead/C3-R4-latest-review/pipeline template,
/// same real-chain assertions; adds layer timestamps and tool-correlation metadata only).
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/chat_reducer.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/session_manager.dart';
import '__APP_URI__/test/runtime/engine_lifecycle_test.dart' show Native;
import '__APP_URI__/test/runtime/session_runtime_test.dart' show Workspaces;

class ProbeStartup extends EngineStartupIo {
  ProbeStartup(this.root, this.cli);
  final Directory root;
  final String cli;
  @override Future<Directory> supportDir() async => root;
  @override Future<File> piCli() async => File(cli);
  @override Future<File> npmCli() async => File('${root.path}/absent-npm.js');
  @override Future<void> ensureLibs() async {}
  @override Future<void> extractNpm() async {}
}

final Stopwatch _monotonic = Stopwatch()..start();
int nowUs() => _monotonic.elapsedMicroseconds; // single monotonic clock shared by all layers

class WireCounters {
  int bytes = 0, chunks = 0, frames = 0, currentLine = 0, maxLine = 0;
  final int t0Us = nowUs();
  final List<List<int>> currentChunk = [<int>[]];
  final List<Map<String, dynamic>> lines = <Map<String, dynamic>>[];
  void add(List<int> chunk) {
    bytes += chunk.length; chunks++;
    for (final byte in chunk) {
      if (byte == 10) {
        frames++;
        if (currentLine > maxLine) maxLine = currentLine;
        final raw = utf8.decode(currentChunk[0], allowMalformed: true);
        Map<String, dynamic> meta = <String, dynamic>{'frame': frames, 'tUs': nowUs() - t0Us, 'bytes': currentLine};
        try {
          final decoded = jsonDecode(raw);
          if (decoded is Map<String, dynamic>) {
            meta['type'] = decoded['type'];
            if (decoded['toolCallId'] is String) meta['toolCallId'] = decoded['toolCallId'];
            final message = decoded['message'];
            if (message is Map && message['role'] is String) meta['role'] = message['role'];
          }
        } catch (_) {}
        lines.add(meta);
        currentLine = 0;
        currentChunk[0] = <int>[];
      } else {
        currentLine++;
        currentChunk[0].add(byte);
      }
    }
  }
}

class ObservedProcess implements Process {
  ObservedProcess(this.inner, this.wire);
  final Process inner;
  final WireCounters wire;
  @override IOSink get stdin => inner.stdin;
  @override Stream<List<int>> get stdout => inner.stdout.map((chunk) { wire.add(chunk); return chunk; });
  @override Stream<List<int>> get stderr => inner.stderr;
  @override Future<int> get exitCode => inner.exitCode;
  @override int get pid => inner.pid;
  @override bool kill([ProcessSignal signal = ProcessSignal.sigterm]) => inner.kill(signal);
}

class ProbeLauncher extends EngineProcessLauncher {
  ProbeLauncher(this.config, this.wire);
  final Map<String, dynamic> config;
  final WireCounters wire;
  @override Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final clean = {...environment};
    clean.removeWhere((key, _) => ['API_KEY', 'TOKEN', 'SECRET', 'CREDENTIAL'].any((word) => key.toUpperCase().contains(word)));
    clean['C1_MULTI_IMAGE'] = config['image'] as String;
    clean['PI_SKIP_VERSION_CHECK'] = '1';
    final process = await Process.start(config['node'] as String, [...arguments,
      '--no-session', '--no-extensions', '--no-skills', '--no-prompt-templates',
      '-e', config['extension'] as String, '--provider', 'probe-c1-r2', '--model', 'c1-r2', '--thinking', 'off'],
      workingDirectory: workingDirectory, environment: clean, includeParentEnvironment: false);
    return ObservedProcess(process, wire);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('real Node -> stdout frames -> EngineService -> SessionManager -> ChatReducer correlation', () async {
    final config = jsonDecode(File(Platform.environment['C3_PIPELINE_CONFIG']!).readAsStringSync()) as Map<String, dynamic>;
    final support = Directory(config['support'] as String)..createSync(recursive: true);
    final workspace = Directory(config['workspace'] as String)..createSync(recursive: true);
    File('${support.path}/libnode.so').writeAsStringSync('test native boundary; launcher uses actual Node');
    final wire = WireCounters();
    final engine = EngineService(launcher: ProbeLauncher(config, wire), startupIo: ProbeStartup(support, config['cli'] as String), platform: Native(support));
    engine.cwdOverride = workspace.path;
    final sessions = SessionManager(service: engine, workspace: Workspaces(support));
    final reducer = ChatReducer();
    final consumer = sessions.attachConsumer();
    final settled = Completer<void>();
    final runT0Us = nowUs();
    final engineRows = <Map<String, dynamic>>[];
    final reducerCards = <Map<String, dynamic>>[];
    final errors = <String>[];
    final subscription = engine.events.listen((event) {
      final type = '${event['type']}';
      final stamp = event['_pipocket'] as EngineEventStamp?;
      final recvUs = nowUs() - runT0Us;
      final timing = Stopwatch()..start();
      try {
        sessions.consumeRunEvent(event, consumer, () => reducer.handleEvent(event));
        if (type == 'agent_settled' && !settled.isCompleted) settled.complete();
      } catch (error) {
        errors.add(error.runtimeType.toString());
        if (!settled.isCompleted) settled.completeError(StateError('pipeline consumer failed'));
      } finally {
        timing.stop();
      }
      final row = <String, dynamic>{
        'seq': stamp?.seq, 'generationId': stamp?.generationId, 'stopIntent': stamp?.stopIntent,
        'type': type, 'recvUs': recvUs, 'reduceUs': timing.elapsedMicroseconds,
      };
      if (type == 'tool_execution_start' || type == 'tool_execution_end') {
        row['toolCallId'] = event['toolCallId'];
        row['runningCards'] = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool' && b.runningTool).length;
      }
      if (type == 'tool_execution_end' || type == 'agent_settled' || type == 'message_end') {
        reducerCards.addAll(reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').map((card) => <String, dynamic>{
          'at': nowUs() - runT0Us, 'afterType': type, 'id': card.id, 'running': card.runningTool,
          'error': card.isError, 'aborted': card.aborted, 'outputCharacters': card.output.length,
          'finalMarker': card.output.contains('FINAL-${card.id.substring(card.id.length - 1)}'),
          'partialMarker': card.output.contains('partial-'), 'imageCount': card.images.length,
        }));
      }
      engineRows.add(row);
    });
    var promptSuccess = false, settledReached = false;
    final report = <String, dynamic>{};
    try {
      await engine.start();
      final ready = await engine.rpc({'type': 'get_state'}, timeout: const Duration(seconds: 60));
      if (ready['success'] != true) throw StateError('actual CLI did not answer get_state');
      final promptStarted = Stopwatch()..start();
      final reply = await sessions.runPrompt({'type': 'prompt', 'message': 'C1R2 large'}, timeout: const Duration(seconds: 60));
      promptSuccess = reply['success'] == true;
      await settled.future.timeout(const Duration(seconds: 60));
      settledReached = true;
      promptStarted.stop();
      await Future<void>.delayed(const Duration(milliseconds: 30));
      final cards = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
      final finalText = reducer.msgs.expand((m) => m.blocks).any((b) => b.kind == 'text' && b.text.contains('C1 final large'));
      final toolEnds = engineRows.where((row) => row['type'] == 'tool_execution_end').toList();
      final join = <Map<String, dynamic>>[];
      for (final id in cards.map((c) => c.id)) {
        final engineEnd = engineRows.where((r) => r['type'] == 'tool_execution_end' && r['toolCallId'] == id).toList();
        final frames = wire.lines.where((l) => l['toolCallId'] == id || (l['type'] == 'tool_execution_end')).toList();
        final card = cards.firstWhere((c) => c.id == id);
        join.add({
          'toolCallId': id,
          'rpcStdoutFrame': frames.isEmpty ? null : frames.first,
          'rpcStdoutFrameCount': frames.length,
          'engineToolEnd': engineEnd.isEmpty ? null : engineEnd.first,
          'reducerCard': {'outputCharacters': card.output.length, 'running': card.runningTool, 'error': card.isError,
                          'aborted': card.aborted, 'imageCount': card.images.length,
                          'finalMarker': card.output.contains('FINAL-${id.substring(id.length - 1)}')},
        });
      }
      report.addAll({
        'scope': 'real local Node owned by EngineService; real JSONL stdout -> EngineService events -> SessionManager.consumeRunEvent -> ChatReducer. No widget/layout/device claims. Metadata only; raw frames not archived.',
        'sourceHashes': config['sourceHashes'],
        'promptSuccess': promptSuccess, 'settledReached': settledReached,
        'elapsedMilliseconds': promptStarted.elapsedMilliseconds,
        'wire': {'bytes': wire.bytes, 'chunks': wire.chunks, 'frames': wire.frames, 'maxLineBytes': wire.maxLine},
        'engineEventRows': engineRows,
        'engineEventCounts': {for (final row in engineRows) '${row['type']}': engineRows.where((r) => r['type'] == row['type']).length},
        'rpcStdoutLines': wire.lines,
        'toolJoin': join,
        'toolEndCount': toolEnds.length,
        'reducerCardSnapshots': reducerCards.take(60).toList(),
        'consumerErrors': errors,
        'runBarrier': engine.hasRunBarrier, 'runUnknown': engine.runUnknown,
        'finalAssistantObserved': finalText,
        'cards': cards.map((card) => {'id': card.id, 'running': card.runningTool, 'error': card.isError,
            'aborted': card.aborted, 'argumentCharacters': card.args.length, 'outputCharacters': card.output.length,
            'imageCount': card.images.length, 'finalMarkerPresent': card.output.contains('FINAL-${card.id.substring(card.id.length - 1)}'),
            'partialMarkerPresent': card.output.contains('partial-')}).toList(),
        'rawFramesArchived': false,
      });
      File(config['result'] as String).writeAsStringSync(jsonEncode(report));
      expect(promptSuccess, isTrue);
      expect(settledReached, isTrue);
      expect(toolEnds.length, 3);
      expect(join.length, 3);
      expect(join.every((row) => row['rpcStdoutFrame'] != null && row['engineToolEnd'] != null), isTrue);
      expect(join.every((row) => (row['reducerCard'] as Map)['finalMarker'] == true && (row['reducerCard'] as Map)['running'] == false), isTrue);
      expect(join.map((row) => (row['engineToolEnd'] as Map)['recvUs']).toList(), orderedEquals(join.map((row) => (row['engineToolEnd'] as Map)['recvUs']).toList()..sort()));
      expect(errors, isEmpty);
    } finally {
      if (!File(config['result'] as String).existsSync()) {
        File(config['result'] as String).writeAsStringSync(jsonEncode({'scope': 'real local pipeline, incomplete', 'promptSuccess': promptSuccess, 'settledReached': settledReached, 'wire': {'bytes': wire.bytes, 'frames': wire.frames}, 'engineEventRows': engineRows, 'consumerErrors': errors}));
      }
      await subscription.cancel();
      sessions.detachConsumer(consumer);
      await engine.stop();
    }
  }, timeout: const Timeout(Duration(minutes: 3)));
}