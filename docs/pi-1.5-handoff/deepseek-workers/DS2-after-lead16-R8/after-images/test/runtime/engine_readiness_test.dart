import 'dart:async';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';

import 'engine_lifecycle_test.dart' as lifecycle;
import 'settings_override.dart';

class ProbeLauncher extends EngineProcessLauncher {
  final processes = <Process>[];
  @override Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final p = await Process.start('F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe',
      [File('test/runtime/readiness_probe_engine.dart').absolute.path],
      workingDirectory: workingDirectory, environment: environment);
    processes.add(p);
    return p;
  }
}

class FastScheduler extends EngineScheduler {
  FastScheduler({this.probeTimeoutMs = 300});
  final int probeTimeoutMs;
  int readinessRetries = 0;
  @override Timer timer(Duration delay, void Function() action) {
    if (delay == const Duration(seconds: 15)) readinessRetries++;
    return Timer(delay == const Duration(seconds: 30) ? Duration(milliseconds: probeTimeoutMs)
      : delay == const Duration(seconds: 15) ? const Duration(milliseconds: 100) : delay, action);
  }
}

class HoldReadinessLauncher extends lifecycle.Launcher {
  @override Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final process = await super.start(executable, arguments,
      workingDirectory: workingDirectory, environment: environment) as lifecycle.LocalProcess;
    process.receive = (command) {
      if (command['type'] == 'get_state' || command['id'] == null) return;
      process.emit({'type': 'response', 'id': command['id'], 'command': command['type'],
        'success': true, 'data': {'commands': <dynamic>[]}});
    };
    return process;
  }
}

class FailingOnceSink implements IOSink {
  FailingOnceSink(this.delegate, this.error);
  final IOSink delegate;
  final Object error;
  bool fail = true;
  @override void add(List<int> data) {
    if (fail) { fail = false; throw error; }
    delegate.add(data);
  }
  @override void writeln([Object? object = '']) => delegate.writeln(object);
  @override Future<void> close() => delegate.close();
  @override dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

Future<void> until(bool Function() condition, String label) async {
  final deadline = DateTime.now().add(const Duration(seconds: 5));
  while (!condition()) {
    if (DateTime.now().isAfter(deadline)) throw StateError('timeout: $label');
    await Future<void>.delayed(const Duration(milliseconds: 20));
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('real EngineService keeps live process separate from RPC readiness', () async {
    final root = Directory.systemTemp.createTempSync('readiness-case-');
    final launcher = ProbeLauncher();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: FastScheduler(),
      settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      expect(service.status.value, EngineStatus.running);
      final failure = await lifecycle.outcome(service.rpc({'type': 'get_state'}, timeout: const Duration(milliseconds: 150)));
      expect(failure, isA<RpcException>());
      await until(() => File('${root.path}/readiness-requests.jsonl').existsSync(), 'real subprocess received get_state');
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.unresponsive, 'unresponsive');
      expect(service.isRunning, isTrue);
      expect(service.status.value, EngineStatus.running);
      File('${root.path}/readiness-allow').writeAsStringSync('allow');
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'recovered');
      expect(service.isRunning, isTrue);
      await service.stop();
      expect(service.rpcReadiness.value, EngineRpcReadiness.offline);
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('stop during running notification cannot publish checking afterwards', () async {
    final root = Directory.systemTemp.createTempSync('readiness-stop-case-');
    final launcher = ProbeLauncher();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: FastScheduler(),
      settingsTransactionOverride: skipSettingsTransaction);
    void onStatus() {
      if (service.status.value == EngineStatus.running) unawaited(service.stop());
    }
    service.status.addListener(onStatus);
    try {
      await lifecycle.outcome(service.start());
      await until(() => service.status.value == EngineStatus.stopped, 'stop completes');
      expect(service.rpcReadiness.value, EngineRpcReadiness.offline);
    } finally {
      service.status.removeListener(onStatus);
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  for (final desired in [EngineRpcReadiness.ready, EngineRpcReadiness.unresponsive]) {
    test('stop during $desired notification creates no old retry', () async {
      final root = Directory.systemTemp.createTempSync('readiness-listener-stop-');
      final launcher = ProbeLauncher();
      final scheduler = FastScheduler();
      File('${root.path}/cli.js').writeAsStringSync('// controlled');
      File('${root.path}/libnode.so').writeAsStringSync('controlled');
      if (desired == EngineRpcReadiness.ready) {
        File('${root.path}/readiness-allow').writeAsStringSync('allow');
      }
      final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
        platform: lifecycle.Native(root), scheduler: scheduler,
        settingsTransactionOverride: skipSettingsTransaction);
      var observed = false;
      var retriesAtNotification = -1;
      void onReadiness() {
        if (service.rpcReadiness.value == desired) {
          observed = true;
          retriesAtNotification = scheduler.readinessRetries;
          unawaited(service.stop());
        }
      }
      service.rpcReadiness.addListener(onReadiness);
      try {
        await lifecycle.outcome(service.start());
        await until(() => observed && service.status.value == EngineStatus.stopped, 'listener stops engine');
        await Future<void>.delayed(const Duration(milliseconds: 200));
        expect(service.rpcReadiness.value, EngineRpcReadiness.offline);
        // A pre-notification timeout may have scheduled one legitimate retry;
        // stopping at the notification must not create additional retries.
        expect(retriesAtNotification, lessThanOrEqualTo(1));
        expect(scheduler.readinessRetries, retriesAtNotification);
      } finally {
        service.rpcReadiness.removeListener(onReadiness);
        await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
        for (final process in launcher.processes) { process.kill(); }
        if (root.existsSync()) root.deleteSync(recursive: true);
      }
    });
  }
  test('old generation get_state reply cannot mark new generation ready', () async {
    final root = Directory.systemTemp.createTempSync('readiness-stale-case-');
    final launcher = HoldReadinessLauncher();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      final old = launcher.processes.single;
      await old.saw('get_state');
      final oldId = old.commands.firstWhere((c) => c['type'] == 'get_state')['id'];
      old.killExits = false;
      old.keepStdout = true;
      final stopping = lifecycle.outcome(service.stop());
      await old.killRequested.future;
      final starting = lifecycle.outcome(service.start());
      await lifecycle.tick(30);
      old.finish();
      await stopping;
      await starting;
      expect(launcher.processes.length, 2);
      final current = launcher.processes.last;
      await current.saw('get_state');
      final currentId = current.commands.firstWhere((c) => c['type'] == 'get_state')['id'];
      expect(currentId, isNot(oldId));
      expect(service.rpcReadiness.value, EngineRpcReadiness.checking);
      old.emit({'type': 'response', 'id': oldId, 'command': 'get_state', 'success': true, 'data': <String, dynamic>{}});
      await lifecycle.tick(100);
      expect(service.rpcReadiness.value, EngineRpcReadiness.checking);
      current.emit({'type': 'response', 'id': currentId, 'command': 'get_state', 'success': true, 'data': <String, dynamic>{}});
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'new response accepted');
    } finally {
      for (final process in launcher.processes) { process.killExits = true; process.keepStdout = false; }
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { await process.dispose(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('successful readiness stays quiet while idle and tracks a later get_state timeout', () async {
    final root = Directory.systemTemp.createTempSync('readiness-idle-case-');
    final launcher = ProbeLauncher();
    final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final allow = File('${root.path}/readiness-allow')..writeAsStringSync('allow');
    final requests = File('${root.path}/readiness-requests.jsonl');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial response');
      // A slow host can make the first probe time out before readiness turns
      // ready; the product then legitimately retries once. Idle quietness is
      // measured from the ready event, not from process start.
      final retriesAtReady = scheduler.readinessRetries;
      final requestsAtReady = requests.readAsLinesSync().length;
      expect(retriesAtReady, lessThanOrEqualTo(1));
      expect(requestsAtReady, lessThanOrEqualTo(2));
      await Future<void>.delayed(const Duration(milliseconds: 450));
      expect(scheduler.readinessRetries, retriesAtReady);
      expect(requests.readAsLinesSync().length, requestsAtReady);
      allow.deleteSync();
      final result = await lifecycle.outcome(service.rpc({'type': 'get_state'}, timeout: const Duration(milliseconds: 150)));
      expect(result, isA<RpcException>());
      expect(service.rpcReadiness.value, EngineRpcReadiness.unresponsive);
      allow.writeAsStringSync('allow');
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'retry recovered');
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('unresponsive background does not run retries and foreground rechecks', () async {
    final root = Directory.systemTemp.createTempSync('readiness-background-case-');
    final launcher = ProbeLauncher();
    final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.unresponsive, 'initial timeout');
      await service.setAppForeground(false);
      final attempts = scheduler.readinessRetries;
      await Future<void>.delayed(const Duration(milliseconds: 450));
      expect(scheduler.readinessRetries, attempts);
      File('${root.path}/readiness-allow').writeAsStringSync('allow');
      await service.setAppForeground(true);
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'foreground response');
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('older timed-out probe cannot override a newer successful request', () async {
    final root = Directory.systemTemp.createTempSync('readiness-epoch-case-');
    final launcher = HoldReadinessLauncher();
    final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      final process = launcher.processes.single;
      int count() => process.commands.where((c) => c['type'] == 'get_state').length;
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.checking && count() >= 2, 'retry in flight');
      final request = service.rpc({'type': 'get_state'}, timeout: const Duration(seconds: 2));
      await until(() => count() >= 3, 'user request reached process');
      final userId = process.commands.where((c) => c['type'] == 'get_state').last['id'];
      process.emit({'type': 'response', 'id': userId, 'command': 'get_state', 'success': true, 'data': <String, dynamic>{}});
      await request;
      expect(service.rpcReadiness.value, EngineRpcReadiness.ready);
      final attempts = scheduler.readinessRetries;
      await Future<void>.delayed(const Duration(milliseconds: 450));
      expect(service.rpcReadiness.value, EngineRpcReadiness.ready);
      expect(scheduler.readinessRetries, attempts);
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { await process.dispose(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('stop during a user get_state timeout notification schedules no retry', () async {
    final root = Directory.systemTemp.createTempSync('readiness-request-stop-');
    final launcher = ProbeLauncher();
    final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final allow = File('${root.path}/readiness-allow')..writeAsStringSync('allow');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    void onReadiness() {
      if (service.rpcReadiness.value == EngineRpcReadiness.unresponsive) unawaited(service.stop());
    }
    try {
      await service.start();
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial response');
      final retriesAtReady = scheduler.readinessRetries;
      service.rpcReadiness.addListener(onReadiness);
      allow.deleteSync();
      await lifecycle.outcome(service.rpc({'type': 'get_state'}, timeout: const Duration(milliseconds: 150)));
      await until(() => service.status.value == EngineStatus.stopped, 'listener stops');
      expect(service.rpcReadiness.value, EngineRpcReadiness.offline);
      expect(scheduler.readinessRetries, retriesAtReady);
    } finally {
      service.rpcReadiness.removeListener(onReadiness);
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('returning to foreground while a check is in flight does not duplicate it', () async {
    final root = Directory.systemTemp.createTempSync('readiness-foreground-inflight-');
    final launcher = ProbeLauncher();
    final scheduler = FastScheduler(probeTimeoutMs: 1000);
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final requests = File('${root.path}/readiness-requests.jsonl');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      await until(() => requests.existsSync(), 'initial probe delivered');
      expect(service.rpcReadiness.value, EngineRpcReadiness.checking);
      await service.setAppForeground(false);
      await service.setAppForeground(true);
      await Future<void>.delayed(const Duration(milliseconds: 80));
      expect(requests.readAsLinesSync().length, 1);
      expect(service.rpcReadiness.value, EngineRpcReadiness.checking);
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('returning to foreground after success performs one fresh check', () async {
    final root = Directory.systemTemp.createTempSync('readiness-foreground-ready-');
    final launcher = ProbeLauncher();
    final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    File('${root.path}/readiness-allow').writeAsStringSync('allow');
    final requests = File('${root.path}/readiness-requests.jsonl');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial response');
      final requestsAtReady = requests.readAsLinesSync().length;
      expect(requestsAtReady, lessThanOrEqualTo(2));
      await service.setAppForeground(false);
      await Future<void>.delayed(const Duration(milliseconds: 150));
      expect(requests.readAsLinesSync().length, requestsAtReady);
      await service.setAppForeground(true);
      await until(() => requests.readAsLinesSync().length == requestsAtReady + 1 && service.rpcReadiness.value == EngineRpcReadiness.ready, 'fresh foreground response');
      await Future<void>.delayed(const Duration(milliseconds: 150));
      expect(requests.readAsLinesSync().length, requestsAtReady + 1);
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('newer get_state timeout is not hidden by older request success', () async {
    final root = Directory.systemTemp.createTempSync('readiness-newer-timeout-');
    final launcher = HoldReadinessLauncher();
    final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      final process = launcher.processes.single;
      int count() => process.commands.where((c) => c['type'] == 'get_state').length;
      await until(() => count() >= 1, 'initial probe');
      var id = process.commands.where((c) => c['type'] == 'get_state').last['id'];
      process.emit({'type': 'response', 'id': id, 'command': 'get_state', 'success': true, 'data': <String,dynamic>{}});
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial ready');
      final first = service.rpc({'type': 'get_state'}, timeout: const Duration(seconds: 2));
      final second = lifecycle.outcome(service.rpc({'type': 'get_state'}, timeout: const Duration(milliseconds: 250)));
      await until(() => count() >= 3, 'both requests');
      id = process.commands.where((c) => c['type'] == 'get_state').toList()[1]['id'];
      process.emit({'type': 'response', 'id': id, 'command': 'get_state', 'success': true, 'data': <String,dynamic>{}});
      await first;
      expect(await second, isA<RpcException>());
      expect(service.rpcReadiness.value, EngineRpcReadiness.unresponsive);
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { await process.dispose(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('two timed-out prompt requests trigger one bounded connection check', () async {
    final root = Directory.systemTemp.createTempSync('readiness-prompt-timeout-');
    final launcher = HoldReadinessLauncher();
    final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root),
      platform: lifecycle.Native(root), scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      final process = launcher.processes.single..allowPrompt = true;
      int count() => process.commands.where((c) => c['type'] == 'get_state').length;
      await until(() => count() >= 1, 'initial probe');
      final id = process.commands.where((c) => c['type'] == 'get_state').first['id'];
      process.emit({'type': 'response', 'id': id, 'command': 'get_state', 'success': true, 'data': <String,dynamic>{}});
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial ready');
      process.receive = (c) { if (c['type'] != 'prompt' && c['type'] != 'get_state' && c['id'] != null) process.emit({'type':'response','id':c['id'],'command':c['type'],'success':true}); };
      final a = lifecycle.outcome(service.rpc({'type': 'prompt', 'message': 'controlled'}, timeout: const Duration(milliseconds: 150)));
      final b = lifecycle.outcome(service.rpc({'type': 'prompt', 'message': 'controlled'}, timeout: const Duration(milliseconds: 150)));
      expect(await a, isA<RpcException>());
      expect(await b, isA<RpcException>());
      await until(() => count() >= 2, 'connection check');
      await lifecycle.tick(80);
      expect(count(), 2);
      expect(service.rpcReadiness.value, EngineRpcReadiness.checking);
      final secondId = process.commands.where((c) => c['type'] == 'get_state').last['id'];
      process.emit({'type':'response','id':secondId,'command':'get_state','success':true,'data':<String,dynamic>{}});
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'verified healthy');
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { await process.dispose(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('retry in flight survives a background foreground transition without duplicate', () async {
    final root = Directory.systemTemp.createTempSync('readiness-retry-background-');
    final launcher = ProbeLauncher(); final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    final requests = File('${root.path}/readiness-requests.jsonl');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root), platform: lifecycle.Native(root),
      scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      await until(() => requests.existsSync() && requests.readAsLinesSync().length >= 2, 'retry sent');
      final sentDuringRetry = requests.readAsLinesSync().length;
      await service.setAppForeground(false);
      await service.setAppForeground(true);
      await lifecycle.tick(80);
      expect(requests.readAsLinesSync().length, sentDuringRetry);
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('actual resume pair performs only one get_state', () async {
    final root = Directory.systemTemp.createTempSync('readiness-resume-pair-');
    final launcher = ProbeLauncher(); final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    File('${root.path}/readiness-allow').writeAsStringSync('allow');
    final requests = File('${root.path}/readiness-requests.jsonl');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root), platform: lifecycle.Native(root),
      scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial ready');
      final requestsAtReady = requests.readAsLinesSync().length;
      await service.setAppForeground(false);
      await Future.wait([service.setAppForeground(true), service.reconcile()]);
      await until(() => requests.readAsLinesSync().length >= requestsAtReady + 1, 'resume checked');
      await lifecycle.tick(120);
      expect(requests.readAsLinesSync().length, requestsAtReady + 1);
    } finally {
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('checking listener that backgrounds the app prevents the new foreground probe', () async {
    final root = Directory.systemTemp.createTempSync('readiness-background-listener-');
    final launcher = ProbeLauncher(); final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    File('${root.path}/readiness-allow').writeAsStringSync('allow');
    final requests = File('${root.path}/readiness-requests.jsonl');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root), platform: lifecycle.Native(root),
      scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    void onReadiness() { if (service.rpcReadiness.value == EngineRpcReadiness.checking) unawaited(service.setAppForeground(false)); }
    try {
      await service.start();
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial ready');
      final requestsAtReady = requests.readAsLinesSync().length;
      await service.setAppForeground(false);
      service.rpcReadiness.addListener(onReadiness);
      await service.setAppForeground(true);
      await lifecycle.tick(120);
      expect(service.appForeground, isFalse);
      expect(requests.readAsLinesSync().length, requestsAtReady);
    } finally {
      service.rpcReadiness.removeListener(onReadiness);
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  test('late foreground resume does not probe after a newer background transition', () async {
    final root = Directory.systemTemp.createTempSync('readiness-late-foreground-');
    final launcher = ProbeLauncher(); final scheduler = FastScheduler();
    final startup = lifecycle.Startup(root);
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    File('${root.path}/readiness-allow').writeAsStringSync('allow');
    final requests = File('${root.path}/readiness-requests.jsonl');
    final service = EngineService(launcher: launcher, startupIo: startup, platform: lifecycle.Native(root),
      scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    try {
      await service.start();
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial ready');
      final requestsAtReady = requests.readAsLinesSync().length;
      await service.setAppForeground(false);
      service.pendingForegroundResume = true;
      startup.supportGate = Completer<void>();
      final oldForeground = service.setAppForeground(true);
      await lifecycle.tick(30);
      await service.setAppForeground(false);
      startup.supportGate!.complete();
      await oldForeground;
      await lifecycle.tick(100);
      expect(service.appForeground, isFalse);
      expect(requests.readAsLinesSync().length, requestsAtReady);
    } finally {
      if (startup.supportGate != null && !startup.supportGate!.isCompleted) startup.supportGate!.complete();
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  for (final invalid in ['rejected', 'wrong-command']) {
    test('newer $invalid get_state cannot leave stale probe checking forever', () async {
      final root = Directory.systemTemp.createTempSync('readiness-invalid-response-');
      final launcher = HoldReadinessLauncher(); final scheduler = FastScheduler(probeTimeoutMs: 1000);
      File('${root.path}/cli.js').writeAsStringSync('// controlled');
      File('${root.path}/libnode.so').writeAsStringSync('controlled');
      final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root), platform: lifecycle.Native(root),
        scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
      try {
        await service.start();
        final process = launcher.processes.single;
        int count() => process.commands.where((c) => c['type'] == 'get_state').length;
        await until(() => count() == 1, 'initial probe');
        final originalId = process.commands.where((c) => c['type'] == 'get_state').first['id'];
        final newer = service.rpc({'type':'get_state'}, timeout: const Duration(seconds: 2));
        await until(() => count() == 2, 'newer request');
        final newerId = process.commands.where((c) => c['type'] == 'get_state').last['id'];
        process.emit({'type':'response','id':newerId,'command':invalid == 'wrong-command' ? 'get_commands' : 'get_state',
          'success':invalid == 'wrong-command', 'data':<String,dynamic>{}});
        await newer;
        process.emit({'type':'response','id':originalId,'command':'get_state','success':true,'data':<String,dynamic>{}});
        await lifecycle.tick(40);
        expect(service.rpcReadiness.value.name, 'failed');
        expect(scheduler.readinessRetries, greaterThan(0));
      } finally {
        await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
        for (final process in launcher.processes) { await process.dispose(); }
        if (root.existsSync()) root.deleteSync(recursive: true);
      }
    });
  }
  test('checking listener reentering foreground cannot create two probes', () async {
    final root = Directory.systemTemp.createTempSync('readiness-reentrant-foreground-');
    final launcher = ProbeLauncher(); final scheduler = FastScheduler();
    File('${root.path}/cli.js').writeAsStringSync('// controlled');
    File('${root.path}/libnode.so').writeAsStringSync('controlled');
    File('${root.path}/readiness-allow').writeAsStringSync('allow');
    final requests = File('${root.path}/readiness-requests.jsonl');
    final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root), platform: lifecycle.Native(root),
      scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
    var switched = false;
    void onReadiness() {
      if (!switched && service.rpcReadiness.value == EngineRpcReadiness.checking) {
        switched = true;
        unawaited(service.setAppForeground(false));
        unawaited(service.setAppForeground(true));
      }
    }
    try {
      await service.start();
      await until(() => service.rpcReadiness.value == EngineRpcReadiness.ready, 'initial ready');
      final requestsAtReady = requests.readAsLinesSync().length;
      await service.setAppForeground(false);
      service.rpcReadiness.addListener(onReadiness);
      await service.setAppForeground(true);
      await until(() => switched && service.rpcReadiness.value == EngineRpcReadiness.ready, 'reentered and ready');
      await lifecycle.tick(80);
      expect(requests.readAsLinesSync().length, requestsAtReady + 1);
    } finally {
      service.rpcReadiness.removeListener(onReadiness);
      await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
      for (final process in launcher.processes) { process.kill(); }
      if (root.existsSync()) root.deleteSync(recursive: true);
    }
  });
  for (final failure in ['state', 'socket']) {
    test('newer get_state $failure write failure does not leave checking stuck', () async {
      final root = Directory.systemTemp.createTempSync('readiness-write-failure-');
      final launcher = HoldReadinessLauncher(); final scheduler = FastScheduler(probeTimeoutMs: 1000);
      File('${root.path}/cli.js').writeAsStringSync('// controlled');
      File('${root.path}/libnode.so').writeAsStringSync('controlled');
      final service = EngineService(launcher: launcher, startupIo: lifecycle.Startup(root), platform: lifecycle.Native(root),
        scheduler: scheduler, settingsTransactionOverride: skipSettingsTransaction);
      try {
        await service.start();
        final process = launcher.processes.single;
        await process.saw('get_state');
        final oldId = process.commands.firstWhere((c) => c['type'] == 'get_state')['id'];
        process.stdin = FailingOnceSink(process.stdin,
          failure == 'state' ? StateError('controlled write rejected') : const SocketException('controlled write failure'));
        final error = await lifecycle.outcome(service.rpc({'type': 'get_state'}));
        if (failure == 'state') {
          expect(error, isA<RpcNotWrittenException>());
        } else {
          expect(error, isA<SocketException>());
        }
        process.emit({'type':'response','id':oldId,'command':'get_state','success':true,'data':<String,dynamic>{}});
        await lifecycle.tick(40);
        expect(service.rpcReadiness.value.name, 'failed');
        expect(scheduler.readinessRetries, greaterThan(0));
      } finally {
        await lifecycle.outcome(service.stop()).timeout(const Duration(seconds: 5), onTimeout: () => null);
        for (final process in launcher.processes) { await process.dispose(); }
        if (root.existsSync()) root.deleteSync(recursive: true);
      }
    });
  }
}
