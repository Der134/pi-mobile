import 'dart:async';
import 'dart:io';

import 'package:flutter/services.dart';

import 'engine_orphan_cleanup.dart';
import 'engine_setup.dart';
import 'lens_assets.dart';
import 'notification_permission.dart';

class LaunchSpec {
  LaunchSpec({required this.spawnCwd, required this.supportPath,
    required this.home, required this.libs, required this.nodeBin,
    required this.cliPath, required List<String> engineArgs,
    required Map<String, String> env, required this.stopIntent,
    required this.generationId})
      : engineArgs = List.unmodifiable(engineArgs), env = Map.unmodifiable(env);
  final String spawnCwd, supportPath, home, libs, nodeBin, cliPath;
  final List<String> engineArgs;
  final Map<String, String> env;
  final int stopIntent, generationId;
}

class EnginePending {
  final completer = Completer<Map<String, dynamic>>();
  Timer? timer;
}

class EngineGeneration {
  EngineGeneration(this.spec, this.process, {required this.diagFrames});
  final LaunchSpec spec;
  int get generationId => spec.generationId;
  final Process process;
  bool acceptingRpc = false;
  bool exitSeen = false;
  int? exitCode;
  Future<void>? cleanupFuture;
  bool cleanupRunning = false;
  bool cleanupFailed = false;
  Future<void>? stdinCloseFuture;
  Future<void>? cancelStreamsFuture;
  final pending = <String, EnginePending>{};
  StreamSubscription<String>? stdoutSubscription, stderrSubscription;
  final stdoutDone = Completer<void>();
  final stderrDone = Completer<void>();
  final exited = Completer<void>();
  final bool diagFrames;

  /// Engine start identity (from `/proc` starttime) recorded right after the
  /// process was spawned. Cleanup refuses to attribute descendants when this
  /// identity is missing.
  int? rootStartTime;

  /// Snapshot taken while the engine was still the parent; kept so a later
  /// recovery attempt can retry an unconfirmed auxiliary cleanup.
  List<EngineProcessRow>? ownedBefore;

  /// True while an auxiliary-descendant cleanup failure is unconfirmed.
  bool auxCleanupUnconfirmed = false;

  final diagSentAt = <String, DateTime>{};
  final diagSentType = <String, String>{};
}

/// Runtime boundaries; production uses these defaults, tests own their instances.
class EngineProcessLauncher {
  const EngineProcessLauncher();
  Future<Process> start(String executable, List<String> arguments,
          {required String workingDirectory,
          required Map<String, String> environment}) =>
      Process.start(executable, arguments,
          workingDirectory: workingDirectory, environment: environment);
}

class EngineStartupIo {
  const EngineStartupIo();
  Future<Directory> supportDir() => EngineSetup.supportDir();
  Future<File> piCli() => EngineSetup.piCli();
  Future<void> prepareSettingsRuntime() => EngineSetup.prepareSettingsRuntime();
  Future<File> npmCli() => EngineSetup.npmCli();
  Future<void> ensureLibs() => EngineSetup.ensureLibs();
  Future<LensRuntime?> ensureLens(String nativeDir) async =>
      Platform.isAndroid ? await EngineSetup.ensureLens(nativeDir) : null;
  Future<void> extractNpm() => EngineSetup.extractNpm();
}

class EnginePlatform {
  const EnginePlatform();
  Future<String> nativeLibraryDir() async =>
      await const MethodChannel('pipocket/native')
          .invokeMethod<String>('nativeLibraryDir') ?? '';

  /// 设备物理内存（MB），只用于引擎子进程的默认堆预算；读不到时返回 null。
  /// 生产走 /proc/meminfo，测试通过覆写本方法提供受控值。
  Future<int?> deviceTotalMemoryMb() async {
    try {
      final info = File('/proc/meminfo').readAsLinesSync();
      final total = info.firstWhere((l) => l.startsWith('MemTotal:'));
      final kb = int.parse(RegExp(r'(\d+)').firstMatch(total)!.group(1)!);
      return kb ~/ 1024;
    } catch (_) {
      return null;
    }
  }
  Future<void> startForeground() async {
    final ok = await const MethodChannel('pipocket/engine_fg')
        .invokeMethod<bool>('startForeground');
    if (ok == false) throw StateError('startForeground rejected');
  }
  Future<void> stopForeground() async {
    final ok = await const MethodChannel('pipocket/engine_fg')
        .invokeMethod<bool>('stopForeground');
    if (ok == false) throw StateError('stopForeground rejected');
  }
  Future<void> notificationPermission() => ensureNotificationPermission();
}

class EngineActiveMarker {
  const EngineActiveMarker();
  Future<void> set(String supportPath, bool active) async {
    final file = File('$supportPath/engine_active');
    if (active) {
      await file.writeAsString('${DateTime.now().toIso8601String()}\n', flush: true);
    } else if (file.existsSync()) {
      await file.delete();
    }
  }
}

class EngineScheduler {
  const EngineScheduler();
  DateTime now() => DateTime.now();
  Timer timer(Duration delay, void Function() action) => Timer(delay, action);
  Future<void> delay(Duration delay) {
    final done = Completer<void>();
    timer(delay, done.complete);
    return done.future;
  }
}
