import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/config_store.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_setup.dart';
import 'package:pipocket/settings_file_lock.dart';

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
  FakeStartup(this.support, this.piCliPath, this.npmCliPath);
  final Directory support;
  final String piCliPath;
  final String npmCliPath;
  @override Future<Directory> supportDir() async => support;
  @override Future<File> piCli() async => File(piCliPath);
  @override Future<File> npmCli() async => File(npmCliPath);
  @override Future<void> ensureLibs() async {}
  @override Future<void> extractNpm() async {}
}

/// 模拟“引擎资产尚未安装”：真实 EngineSetup.piCli 在 bundle 未安装时抛的类型化错误。
class MissingAssetsStartup extends FakeStartup {
  MissingAssetsStartup(super.support, super.piCliPath, super.npmCliPath);
  @override
  Future<File> piCli() async => throw const EngineAssetsNotInstalledException();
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
    final p = LocalProcess(300 + processes.length);
    processes.add(p);
    return p;
  }
}

String holderProgram() => r"""
const fs = require('node:fs');
const path = require('node:path');
const lockfile = require('node:module').createRequire(process.argv[1])('proper-lockfile');
const file = process.argv[2];
const holdMs = Number(process.argv[3]);
const flagDir = process.argv[4] || '';
const tag = process.argv[5] || 'h';
const release = lockfile.lockSync(file, { realpath: false, stale: 10000 });
try {
  const settings = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
  settings.holderProbe = 1;
  fs.writeFileSync(file, JSON.stringify(settings, null, 2));
  if (flagDir) fs.writeFileSync(path.join(flagDir, 'holder-locked-' + tag + '.flag'), new Date().toISOString());
  const until = Date.now() + holdMs;
  while (Date.now() < until) {}
} finally {
  release();
  if (flagDir) fs.writeFileSync(path.join(flagDir, 'holder-released-' + tag + '.flag'), new Date().toISOString());
}
""";

Future<void> main() async {
  TestWidgetsFlutterBinding.ensureInitialized();
  final nodePath = Platform.environment['DS1_NODE'];
  final piCli = Platform.environment['DS1_PI_CLI'];
  if (nodePath == null || piCli == null) {
    test('DS1 host lock cases skipped (DS1_NODE/DS1_PI_CLI unset)', () {}, skip: true);
    return;
  }
  final root = Directory.systemTemp.createTempSync('ds1-settings-lock-');

  ({EngineService service, Directory support, FakeLauncher launcher}) build({
      String? piCliOverride,
      String nativeDirOverride = '',
      bool assetsMissing = false}) {
    final support = Directory('${root.path}/support')..createSync(recursive: true);
    final native = Directory('${root.path}/native-${DateTime.now().microsecondsSinceEpoch}')
      ..createSync(recursive: true);
    File(nodePath).copySync('${native.path}/libnode.so');
    final npm = File('${support.path}/npm/bin/npm-cli.js')
      ..createSync(recursive: true)..writeAsStringSync('// fixed fake npm cli');
    final launcher = FakeLauncher();
    final service = EngineService(
      launcher: launcher,
      startupIo: assetsMissing
          ? MissingAssetsStartup(support, piCli, npm.path)
          : FakeStartup(support, piCliOverride ?? piCli, npm.path),
      platform: FakeNative(nativeDirOverride.isEmpty ? native.path : nativeDirOverride),
    );
    return (service: service, support: support, launcher: launcher);
  }

  Future<Map<String, dynamic>> readJson(File f) async =>
      jsonDecode(f.readAsStringSync()) as Map<String, dynamic>;

  tearDownAll(() async {
    if (root.existsSync()) root.deleteSync(recursive: true);
  });

  test('startup writes use the common lock and preserve unrelated keys', () async {
    final built = build();
    final settings = File('${built.support.path}/pihome/settings.json')..createSync(recursive: true);
    settings.writeAsStringSync(jsonEncode({
      'userCustom': {'keep': 'DS1'},
      'powerline': {'placement': 'below'},
      'sentinel': 42,
    }));
    // 外部持锁 700ms：启动期写入必须等同把进程放进同一互斥域（等待 + 重新读）。
    final holder = await Process.start(nodePath, ['-e', holderProgram(), piCli, settings.path, '700']);
    await tick(120);
    final startedAt = DateTime.now();
    await built.service.start();
    final startupMs = DateTime.now().difference(startedAt).inMilliseconds;
    await holder.exitCode;
    expect(startupMs, greaterThanOrEqualTo(300));
    expect(built.service.status.value, EngineStatus.running);
    final data = await readJson(settings);
    expect((data['shellPath'] as String).endsWith('libbash.so'), true);
    expect(data['npmCommand'], isA<List<dynamic>>());
    expect((data['npmCommand'] as List).last, endsWith('npm-cli.js'));
    expect(data['userCustom'], {'keep': 'DS1'});
    expect(data['powerline'], {'placement': 'below'});
    expect(data['sentinel'], 42);
    expect(data['holderProbe'], 1);
    expect(Directory('${settings.path}.lock').existsSync(), false);
    await built.service.stop();
  });

  test('custom shell/npm values are preserved byte-for-byte', () async {
    final built = build();
    final settings = File('${built.support.path}/pihome/settings.json')..createSync(recursive: true);
    final original = jsonEncode({
      'shellPath': '/data/custom/zsh',
      'npmCommand': ['/custom/node', '/custom/npm.js', '--flag'],
      'sentinel': 7,
    });
    settings.writeAsStringSync(original);
    await built.service.start();
    expect(settings.readAsStringSync(), original);
    await built.service.stop();
  });

  test('bad settings JSON is rejected during startup and bytes kept', () async {
    final built = build();
    final settings = File('${built.support.path}/pihome/settings.json')..createSync(recursive: true);
    final malformed = utf8.encode('{ broken DS1 settings');
    settings.writeAsBytesSync(malformed);
    Object? error;
    try { await built.service.start(); } catch (e) { error = e; }
    expect(error, isNotNull);
    expect(settings.readAsBytesSync(), malformed);
    final backups = built.support.listSync(recursive: true)
        .whereType<File>()
        .where((f) => f.path.contains('.corrupt-')).length;
    expect(backups, greaterThanOrEqualTo(1));
    settings.writeAsStringSync(jsonEncode({'sentinel': 1}));
    final retry = build();
    await retry.service.start();
    expect(retry.service.status.value, EngineStatus.running);
    expect((await readJson(File('${retry.support.path}/pihome/settings.json')))['sentinel'], 1);
    await retry.service.stop();
  });

  test('pre-install config save works when the installed bundle is absent', () async {
    // 真实安装前：nativeLibraryDir 的 libnode.so 仍在（APK 下发），但 pi bundle 未安装。
    // EngineSetup.piCli 抛 EngineAssetsNotInstalledException，是唯一允许进程内写的可证场景。
    final built = build(assetsMissing: true);
    final settings = File('${built.support.path}/pihome/settings.json')..createSync(recursive: true);
    settings.writeAsStringSync(jsonEncode({'sentinel': 1}));
    await built.service.settingsTransaction(settings, (String? text) {
      final current = ConfigStore.decode(settings, text);
      current['preInstallProbe'] = 1;
      return jsonEncode(current);
    });
    final data = await readJson(settings);
    expect(data['preInstallProbe'], 1);
    expect(data['sentinel'], 1);
    expect(Directory('${settings.path}.lock').existsSync(), false);
  });

  test('idle helper dependency failure must not fall back to bare write', () async {
    // R1 修正：helper 依赖损坏（CLI 存在但 proper-lockfile 不可解析）时，
    // 即使本实例空闲也不得进程内写。安装前保存只允许 EngineAssetsNotInstalledException 场景。
    final invalidCli = File('${root.path}/invalid-cli.js')
      ..writeAsStringSync('// not loadable for proper-lockfile');
    final built = build(piCliOverride: invalidCli.path);
    final settings = File('${built.support.path}/pihome/settings.json')..createSync(recursive: true);
    settings.writeAsStringSync(jsonEncode({'sentinel': 1}));
    final before = settings.readAsBytesSync();
    await expectLater(
      built.service.settingsTransaction(settings, (String? text) {
        final current = ConfigStore.decode(settings, text);
        current['mustNotLand'] = 1;
        return jsonEncode(current);
      }),
      throwsA(isA<SettingsLockException>()),
    );
    expect(settings.readAsBytesSync(), before);
    expect(Directory('${settings.path}.lock').existsSync(), false);
  });

  test('running engine lock failure keeps bytes and reports before holder release', () async {
    final built = build();
    final flags = Directory('${root.path}/flags-run')..createSync(recursive: true);
    final settings = File('${built.support.path}/pihome/settings.json')..createSync(recursive: true);
    settings.writeAsStringSync(jsonEncode({'sentinel': 1}));
    await built.service.start();
    expect(built.service.status.value, EngineStatus.running);
    final holder = await Process.start(nodePath,
        ['-e', holderProgram(), piCli, settings.path, '6000', flags.path, 'run']);
    final lockedFlag = File('${flags.path}/holder-locked-run.flag');
    final releasedFlag = File('${flags.path}/holder-released-run.flag');
    final waitStart = DateTime.now();
    while (!lockedFlag.existsSync() &&
        DateTime.now().difference(waitStart) < const Duration(seconds: 10)) { await tick(20); }
    expect(lockedFlag.existsSync(), true);
    final duringBytes = settings.readAsBytesSync();
    final startedAt = DateTime.now();
    await expectLater(
      built.service.settingsTransaction(settings, (String? text) {
        final current = ConfigStore.decode(settings, text);
        current['mustNotLand'] = 1;
        return jsonEncode(current);
      }),
      throwsA(isA<SettingsLockException>()),
    );
    final failMs = DateTime.now().difference(startedAt).inMilliseconds;
    expect(failMs, lessThan(8000));            // 失败来自 helper 的 5s 锁预算，不是父端 30s 看门狗
    expect(releasedFlag.existsSync(), false);  // 失败时 holder 仍持锁
    expect(settings.readAsBytesSync(), duringBytes);
    await holder.exitCode;
    expect(releasedFlag.existsSync(), true);
    await built.service.settingsTransaction(settings, (String? text) {
      final current = ConfigStore.decode(settings, text);
      current['afterReleaseProbe'] = 1;
      return jsonEncode(current);
    });
    final data = await readJson(settings);
    expect(data['holderProbe'], 1);
    expect(data['afterReleaseProbe'], 1);
    await built.service.stop();
  });

  test('running engine write waits for the real cross-process lock', () async {
    final built = build();
    final settings = File('${built.support.path}/pihome/settings.json')..createSync(recursive: true);
    settings.writeAsStringSync(jsonEncode({'sentinel': 1}));
    await built.service.start();
    final holder = await Process.start(nodePath, ['-e', holderProgram(), piCli, settings.path, '700']);
    await tick(120);
    final started = DateTime.now();
    await built.service.settingsTransaction(settings, (String? text) {
      final current = ConfigStore.decode(settings, text);
      current['runningProbe'] = 1;
      return jsonEncode(current);
    });
    final elapsed = DateTime.now().difference(started).inMilliseconds;
    await holder.exitCode;
    final data = await readJson(settings);
    expect(data['runningProbe'], 1);
    expect(data['holderProbe'], 1);
    expect(elapsed, greaterThanOrEqualTo(300));
    expect(Directory('${settings.path}.lock').existsSync(), false);
    await built.service.stop();
  });

  test('helper protocol success/truncation/timeout through runLockedSettingsTransaction', () async {
    final dir = Directory('${root.path}/protocol')..createSync(recursive: true);
    final helper = File('${dir.path}/fake_helper.mjs')
      ..writeAsStringSync(r"""
import fs from 'node:fs';
import readline from 'node:readline';

const target = process.argv[2];
const mode = process.argv[3];
const input = readline.createInterface({ input: process.stdin });
const messages = input[Symbol.asyncIterator]();
process.stdout.write(JSON.stringify({ text: fs.existsSync(target) ? fs.readFileSync(target, 'utf8') : null }) + String.fromCharCode(10));
if (mode === 'truncate') { process.exit(0); }
if (mode === 'timeout') { setTimeout(() => process.exit(0), 30000); } else {
  const message = await messages.next();
  const frame = JSON.parse(message.value);
  fs.writeFileSync(target, 'frame:' + (frame.next === null ? 'null' : 'next'));
  process.stdout.write(JSON.stringify({ committed: true }) + String.fromCharCode(10));
  input.close();
}
""");
    final target = File('${dir.path}/target.json')..writeAsStringSync('{"a":1}');
    final ok = await Process.start(nodePath, [helper.path, target.path, 'ok']);
    await runLockedSettingsTransaction(ok, (text) => '{"next":2}');
    expect(target.readAsStringSync(), 'frame:next');

    final truncated = await Process.start(nodePath, [helper.path, target.path, 'truncate']);
    await expectLater(runLockedSettingsTransaction(truncated, (text) => '{"x":1}'),
        throwsA(isA<SettingsLockException>()));

    final hanging = await Process.start(nodePath, [helper.path, target.path, 'timeout']);
    await expectLater(
      runLockedSettingsTransaction(hanging, (text) => '{"x":1}',
          timeout: const Duration(milliseconds: 400)),
      throwsA(isA<SettingsLockException>()),
    );
  });
}
