import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/config_store.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_setup.dart';
import 'package:pipocket/settings_file_lock.dart';

// DS1-R1 合约回归（真实边界）：
// - EngineService 真实入口（start / settingsTransaction）；
// - 真实 pi 1.5.0 FileSettingsStorage 作为外部 holder（写 realPiWriter 后持锁 9s）；
// - 真实 proper-lockfile 原始 holder（写 holderProbe 后持锁）；
// - 真实 Node 辅助进程（settingsLockProgram）。
// 需要 env：DS1_NODE、DS1_PI_CLI（含 proper-lockfile 的 pi 入口）、DS1_PI_SM（settings-manager.js）。
// leader 的两个反例判据未改动；这里补充“时序 / 锁现场 / 字节 / 恢复”断言。

Future<void> tick([int ms = 20]) => Future<void>.delayed(Duration(milliseconds: ms));

class InputConsumer implements StreamConsumer<List<int>> {
  InputConsumer(this.receive);
  final void Function(List<int>) receive;
  @override
  Future<void> addStream(Stream<List<int>> stream) async {
    await for (final bytes in stream) { receive(bytes); }
  }

  @override
  Future<void> close() async {}
}

class LocalProcess implements Process {
  LocalProcess(this.pid) {
    stdin = IOSink(InputConsumer((bytes) {
      buffer += utf8.decode(bytes);
      while (buffer.contains('\n')) {
        final split = buffer.indexOf('\n');
        final command = jsonDecode(buffer.substring(0, split)) as Map<String, dynamic>;
        buffer = buffer.substring(split + 1);
        if (command['id'] == null) continue;
        emit({'type': 'response', 'id': command['id'], 'success': true,
          'data': {'commands': <dynamic>[], 'value': 'fixed'}});
      }
    }));
  }
  String buffer = '';
  final out = StreamController<List<int>>();
  final err = StreamController<List<int>>();
  final exited = Completer<int>();
  @override final int pid;
  @override late IOSink stdin;
  @override Stream<List<int>> get stdout => out.stream;
  @override Stream<List<int>> get stderr => err.stream;
  @override Future<int> get exitCode => exited.future;
  void emit(Map<String, dynamic> frame) {
    if (!out.isClosed) out.add(utf8.encode('${jsonEncode(frame)}\n'));
  }
  void finish() {
    if (!exited.isCompleted) exited.complete(0);
    if (!out.isClosed) unawaited(out.close());
    if (!err.isClosed) unawaited(err.close());
  }
  @override bool kill([ProcessSignal signal = ProcessSignal.sigterm]) { finish(); return true; }
  Future<void> dispose() async { finish(); await stdin.close(); }
}

class FakeStartup extends EngineStartupIo {
  FakeStartup(this.support, this.piCliPath, this.npmCliPath, {this.assetsMissing = false});
  final Directory support;
  final String piCliPath;
  final String npmCliPath;
  final bool assetsMissing;
  bool settingsRuntimePrepared = false;
  @override Future<void> prepareSettingsRuntime() async { settingsRuntimePrepared = true; }
  @override Future<Directory> supportDir() async => support;
  @override Future<File> piCli() async {
    if (assetsMissing && !settingsRuntimePrepared) throw const EngineAssetsNotInstalledException();
    return File(piCliPath);
  }
  @override Future<File> npmCli() async => File(npmCliPath);
  @override Future<void> ensureLibs() async {}
  @override Future<void> extractNpm() async {}
}

class FakeNative extends EnginePlatform {
  FakeNative(this.nativeDir);
  final String nativeDir;
  @override Future<String> nativeLibraryDir() async => nativeDir;
  @override Future<void> notificationPermission() async {}
  @override Future<void> startForeground() async {}
  @override Future<void> stopForeground() async {}
}

class FakeLauncher extends EngineProcessLauncher {
  final processes = <LocalProcess>[];
  @override Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final p = LocalProcess(400 + processes.length);
    processes.add(p);
    return p;
  }
}

String piHolderProgram() => r"""
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [sm, target, flag, holdMsArg, field] = process.argv.slice(2);
const mod = await import(pathToFileURL(sm).href);
const storage = new mod.FileSettingsStorage(path.dirname(target), path.dirname(target));
storage.withLock('global', (text) => {
  const data = JSON.parse(text);
  data[field] = 1;
  fs.writeFileSync(flag, String(Date.now()));
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, Number(holdMsArg));
  return JSON.stringify(data);
});
""";

String rawHolderProgram() => r"""
const fs = require('node:fs');
const path = require('node:path');
const lockfile = require('node:module').createRequire(process.argv[1])('proper-lockfile');
const file = process.argv[2];
const holdMs = Number(process.argv[3]);
const flagDir = process.argv[4] || '';
const tag = process.argv[5] || 'raw';
const release = lockfile.lockSync(file, { realpath: false, stale: 10000 });
try {
  const settings = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
  settings.holderProbe = 1;
  fs.writeFileSync(file, JSON.stringify(settings, null, 2));
  if (flagDir) fs.writeFileSync(path.join(flagDir, 'holder-locked-' + tag + '.flag'), String(Date.now()));
  const until = Date.now() + holdMs;
  while (Date.now() < until) {}
} finally {
  release();
  if (flagDir) fs.writeFileSync(path.join(flagDir, 'holder-released-' + tag + '.flag'), String(Date.now()));
}
""";

Directory sharedNative = Directory('');
String node = '', piCli = '', piSm = '';

class Harness {
  Harness(this.name, {this.assetsMissing = false, this.piCliOverride = ''}) {
    root = Directory('${Directory.systemTemp.path}/ds1r1-$name-${DateTime.now().microsecondsSinceEpoch}')
      ..createSync(recursive: true);
    support = Directory('${root.path}/support')..createSync(recursive: true);
    flags = Directory('${root.path}/flags')..createSync(recursive: true);
    invalidCli = File('${root.path}/invalid-cli.js')
      ..writeAsStringSync('// exists, but cannot resolve proper-lockfile');
    npmCli = File('${support.path}/npm/bin/npm-cli.js')
      ..createSync(recursive: true)..writeAsStringSync('// own fixture');
    settings = File('${support.path}/pihome/settings.json')..createSync(recursive: true);
    settings.writeAsStringSync('{"sentinel":42}');
  }
  final String name;
  final bool assetsMissing;
  final String piCliOverride;
  late final Directory root;
  late final Directory support;
  late final Directory flags;
  late final File invalidCli;
  late final File npmCli;
  late final File settings;

  EngineService service() => EngineService(
        launcher: FakeLauncher(),
        startupIo: FakeStartup(support,
            piCliOverride.isNotEmpty ? piCliOverride : piCli, npmCli.path,
            assetsMissing: assetsMissing),
        platform: FakeNative(sharedNative.path),
      );

  Future<Process> startPiHolder({int holdMs = 9000}) async {
    final program = File('${root.path}/pi-holder.mjs')..writeAsStringSync(piHolderProgram());
    final flag = File('${root.path}/pi-holding.flag');
    final holder = await Process.start(node,
        [program.path, piSm, settings.path, flag.path, holdMs.toString(), 'realPiWriter']);
    final deadline = DateTime.now().add(const Duration(seconds: 10));
    while (!flag.existsSync() && DateTime.now().isBefore(deadline)) { await tick(20); }
    if (!flag.existsSync()) { holder.kill(); throw StateError('real pi never locked'); }
    return holder;
  }

  Future<Process> startRawHolder({int holdMs = 9000, String tag = 'raw'}) async {
    final holder = await Process.start(node, [
      '-e', rawHolderProgram(), piCli, settings.path, holdMs.toString(), flags.path, tag,
    ]);
    final flag = File('${flags.path}/holder-locked-$tag.flag');
    final deadline = DateTime.now().add(const Duration(seconds: 10));
    while (!flag.existsSync() && DateTime.now().isBefore(deadline)) { await tick(20); }
    if (!flag.existsSync()) { holder.kill(); throw StateError('raw holder never locked'); }
    return holder;
  }

  int lockedAtMs(String tag) =>
      int.parse(File('${flags.path}/holder-locked-$tag.flag').readAsStringSync().trim());

  Map<String, dynamic> read() =>
      jsonDecode(settings.readAsStringSync()) as Map<String, dynamic>;

  void dispose() {
    if (root.existsSync()) root.deleteSync(recursive: true);
  }
}

Future<Object?> capture(Future<dynamic> future) async {
  try {
    await future;
    return null;
  } catch (error) {
    return error;
  }
}

Future<void> main() async {
  TestWidgetsFlutterBinding.ensureInitialized();
  node = Platform.environment['DS1_NODE'] ?? '';
  piCli = Platform.environment['DS1_PI_CLI'] ?? '';
  piSm = Platform.environment['DS1_PI_SM'] ?? '';
  if (node.isEmpty || piCli.isEmpty || piSm.isEmpty) {
    test('DS1-R1 contract cases skipped (DS1_NODE/DS1_PI_CLI/DS1_PI_SM unset)', () {}, skip: true);
    return;
  }
  sharedNative = Directory.systemTemp.createTempSync('ds1r1-native-');
  File(node).copySync('${sharedNative.path}/libnode.so');

  tearDownAll(() {
    if (sharedNative.existsSync()) sharedNative.deleteSync(recursive: true);
  });

  test('R1: startup never bare-writes while a real pi writer holds the lock', () async {
    final h = Harness('r1');
    try {
      final holder = await h.startPiHolder();
      final lockAtMs = int.parse(File('${h.root.path}/pi-holding.flag').readAsStringSync().trim());
      final before = h.settings.readAsBytesSync();
      final service = h.service();
      final startFailure = await capture(service.start());
      // 等到真实 pi 持锁第 7 秒（原 leader 反例的检查点）
      while (DateTime.now().millisecondsSinceEpoch - lockAtMs < 7000) { await tick(20); }
      final at7 = DateTime.now().millisecondsSinceEpoch - lockAtMs;
      expect(at7, greaterThanOrEqualTo(7000));
      expect(Directory('${h.settings.path}.lock').existsSync(), true,
          reason: 'real pi 在该检查点仍持有 settings.lock');
      expect(h.settings.readAsBytesSync(), before,
          reason: '另一个真实写者持锁期间 settings 必须逐字节不变');
      expect(startFailure, isNotNull, reason: 'helper 依赖故障必须抛出，不得裸写后继续 running');
      expect(service.status.value, isNot(EngineStatus.running));
      await holder.exitCode;
      final afterPi = h.read();
      expect(afterPi['realPiWriter'], 1);
      expect(afterPi.containsKey('shellPath'), false);
      expect(afterPi.containsKey('npmCommand'), false);
      // 恢复：真实 holder 提交后，有效 helper 的新事务保留两方字段
      final retry = h.service();
      await retry.start();
      await retry.stop();
      final recovered = h.read();
      expect(recovered['realPiWriter'], 1);
      expect(recovered['shellPath'], isNotNull);
      expect(recovered['npmCommand'], isNotNull);
    } finally {
      h.dispose();
    }
  });

  test('R2: startup lock wait is bounded and never bare-writes', () async {
    final h = Harness('r2');
    try {
      final holder = await h.startPiHolder();
      final lockAtMs = int.parse(File('${h.root.path}/pi-holding.flag').readAsStringSync().trim());
      final before = h.settings.readAsBytesSync();
      final service = h.service();
      final startedAt = DateTime.now();
      final startFailure = await capture(service.start());
      final failMs = DateTime.now().difference(startedAt).inMilliseconds;
      final failSinceLock = DateTime.now().millisecondsSinceEpoch - lockAtMs;
      expect(startFailure, isNotNull);
      expect(failMs, lessThan(8000),
          reason: '失败应在 helper 的 5s 锁预算内返回，而不是父端 30s 看门狗');
      expect(failSinceLock, lessThan(8000), reason: '失败发生在真实 pi 释放锁之前');
      expect(await isStillRunning(holder), isTrue, reason: '失败时真实 pi 仍持锁');
      expect(h.settings.readAsBytesSync(), before);
      expect(service.status.value, isNot(EngineStatus.running));
      await holder.exitCode;
      final retry = h.service();
      await retry.start();
      await retry.stop();
      final recovered = h.read();
      expect(recovered['realPiWriter'], 1);
      expect(recovered['shellPath'], isNotNull);
      expect(recovered['npmCommand'], isNotNull);
    } finally {
      h.dispose();
    }
  });

  test('R2: helper exits within its own lock budget without parent closing stdin', () async {
    final h = Harness('helper');
    try {
      final holder = await h.startRawHolder(holdMs: 9000, tag: 'hb');
      final snapshot = h.settings.readAsBytesSync();
      final helper = await Process.start(node, ['-e', settingsLockProgram, piCli, h.settings.path]);
      final errCollect = helper.stderr.fold<List<int>>(<int>[], (acc, c) => acc..addAll(c));
      final startedAt = DateTime.now();
      final code = await helper.exitCode.timeout(const Duration(seconds: 8));
      final elapsedMs = DateTime.now().difference(startedAt).inMilliseconds;
      final stderrText = utf8.decode(await errCollect);
      expect(code, 2, reason: '抢锁失败必须非零退出');
      expect(elapsedMs, greaterThanOrEqualTo(4000));
      expect(elapsedMs, lessThan(8000), reason: '5s 锁预算后及时退出，不等父端看门狗');
      expect(stderrText.contains('already being held') || stderrText.contains('ELOCKED'), true);
      expect(h.settings.readAsBytesSync(), snapshot);
      expect(Directory('${h.settings.path}.lock').existsSync(), true);
      expect(await isStillRunning(holder), isTrue, reason: 'helper 失败时 holder 仍持锁');
      await holder.exitCode;
      final service = h.service();
      await service.settingsTransaction(h.settings, (String? text) {
        final current = ConfigStore.decode(h.settings, text);
        current['afterHelperBudget'] = 1;
        return jsonEncode(current);
      });
      final data = h.read();
      expect(data['holderProbe'], 1);
      expect(data['afterHelperBudget'], 1);
    } finally {
      h.dispose();
    }
  });

  test('settings entry: lock budget fails before holder release and recovers', () async {
    final h = Harness('entry');
    try {
      final holder = await h.startRawHolder(holdMs: 9000, tag: 'en');
      final snapshot = h.settings.readAsBytesSync();
      final service = h.service();
      final startedAt = DateTime.now();
      final failure = await capture(service.settingsTransaction(h.settings, (String? text) {
        final current = ConfigStore.decode(h.settings, text);
        current['mustNotLand'] = 1;
        return jsonEncode(current);
      }));
      final failMs = DateTime.now().difference(startedAt).inMilliseconds;
      expect(failure, isA<SettingsLockException>());
      expect(failMs, greaterThanOrEqualTo(4000));
      expect(failMs, lessThan(8000));
      expect(File('${h.flags.path}/holder-released-en.flag').existsSync(), false,
          reason: '失败时 holder 尚未释放');
      expect(h.settings.readAsBytesSync(), snapshot);
      await holder.exitCode;
      await service.settingsTransaction(h.settings, (String? text) {
        final current = ConfigStore.decode(h.settings, text);
        current['afterReleaseProbe'] = 1;
        return jsonEncode(current);
      });
      final data = h.read();
      expect(data['holderProbe'], 1);
      expect(data['afterReleaseProbe'], 1);
    } finally {
      h.dispose();
    }
  });

  test('pre-install save prepares runtime boundary then uses the actual helper', () async {
    final h = Harness('preinstall', assetsMissing: true);
    try {
      final service = h.service();
      await service.settingsTransaction(h.settings, (String? text) {
        final current = ConfigStore.decode(h.settings, text);
        current['preInstallProbe'] = 1;
        return jsonEncode(current);
      });
      final data = h.read();
      expect((service.startupIo as FakeStartup).settingsRuntimePrepared, true);
      expect(data['preInstallProbe'], 1);
      expect(data['sentinel'], 42);
      expect(Directory('${h.settings.path}.lock').existsSync(), false);
    } finally {
      h.dispose();
    }
  });

  test('idle helper dependency failure must not fall back to bare write', () async {
    final h = Harness('nofallback');
    try {
      final invalid = h.invalidCli.path;
      final service = EngineService(
        launcher: FakeLauncher(),
        startupIo: FakeStartup(h.support, invalid, h.npmCli.path),
        platform: FakeNative(sharedNative.path),
      );
      final before = h.settings.readAsBytesSync();
      final failure = await capture(service.settingsTransaction(h.settings, (String? text) {
        final current = ConfigStore.decode(h.settings, text);
        current['mustNotLand'] = 1;
        return jsonEncode(current);
      }));
      expect(failure, isA<SettingsLockException>());
      expect(h.settings.readAsBytesSync(), before);
      expect(Directory('${h.settings.path}.lock').existsSync(), false);
    } finally {
      h.dispose();
    }
  });
}

Future<bool> isStillRunning(Process p) async {
  final result = await Future.any<Object>([
    p.exitCode.then<Object>((code) => true),
    Future<Object>.delayed(const Duration(milliseconds: 50), () => false),
  ]);
  return result == false;
}
