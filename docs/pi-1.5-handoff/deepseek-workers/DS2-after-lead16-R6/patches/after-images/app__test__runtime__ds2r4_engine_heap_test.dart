import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';

import 'engine_lifecycle_test.dart' as helpers;
import 'settings_override.dart';

/// DS2-R4 P6: engine-child-only heap budget.
///
/// Facts under test (both channels are EngineService-created engine children):
///  * RPC channel (start) and one-shot CLI channel (piVersion/runCli) receive the
///    derived NODE_OPTIONS --max-old-space-size=<25% of device RAM, clamped 512..1536>;
///  * an explicit engine_args.json env value wins (existing user configuration path);
///  * nothing is written into the global process environment;
///  * unknown device memory leaves the inherited NODE_OPTIONS untouched.
class HeapNative extends helpers.Native {
  HeapNative(super.root, this.totalMb);
  final int? totalMb;
  @override
  Future<int?> deviceTotalMemoryMb() async => totalMb;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late Directory base;
  late helpers.Launcher launcher;
  late EngineService service;
  late HeapNative native;

  setUp(() {
    base = Directory.systemTemp.createTempSync('ds2r4-engine-heap-');
    File('${base.path}/libnode.so').writeAsStringSync('fake process boundary');
    File('${base.path}/cli.js').writeAsStringSync('// process boundary');
    launcher = helpers.Launcher();
    native = HeapNative(base, 4096);
    service = EngineService(
        settingsTransactionOverride: passthroughSettingsTransaction,
        launcher: launcher,
        startupIo: helpers.Startup(base),
        platform: native);
  });

  tearDown(() async {
    await service.stop();
    for (final process in launcher.processes) {
      await process.dispose();
    }
    if (base.existsSync()) base.deleteSync(recursive: true);
  });

  Future<String?> rpcEnv() async {
    await service.start();
    final env = service.currentLaunchSpec!.env;
    await service.stop();
    return env['NODE_OPTIONS'];
  }

  test('RPC channel derives 25% of device memory within 512..1536', () async {
    final before = Platform.environment['NODE_OPTIONS'];
    expect(await rpcEnv(), '--max-old-space-size=1024');
    expect(Platform.environment['NODE_OPTIONS'], before,
        reason: 'global environment must not be modified');
  });

  test('RPC channel clamps small and large devices', () async {
    native = HeapNative(base, 2048);
    service = EngineService(
        settingsTransactionOverride: passthroughSettingsTransaction,
        launcher: launcher,
        startupIo: helpers.Startup(base),
        platform: native);
    expect(await rpcEnv(), '--max-old-space-size=512');
    native = HeapNative(base, 16384);
    service = EngineService(
        settingsTransactionOverride: passthroughSettingsTransaction,
        launcher: launcher,
        startupIo: helpers.Startup(base),
        platform: native);
    expect(await rpcEnv(), '--max-old-space-size=1536');
  });

  test('unknown device memory leaves inherited NODE_OPTIONS untouched', () async {
    native = HeapNative(base, null);
    service = EngineService(
        settingsTransactionOverride: passthroughSettingsTransaction,
        launcher: launcher,
        startupIo: helpers.Startup(base),
        platform: native);
    final inherited = Platform.environment['NODE_OPTIONS'];
    expect(await rpcEnv(), inherited);
  });

  test('explicit engine_args env NODE_OPTIONS wins over the derived default', () async {
    File('${base.path}/engine_args.json').writeAsStringSync(jsonEncode({
      'env': {'NODE_OPTIONS': '--max-old-space-size=256 --trace-gc'},
    }));
    expect(await rpcEnv(), '--max-old-space-size=256 --trace-gc');
  });

  test('one-shot CLI channel receives the same derived heap budget', () async {
    final node = File(Platform.environment['C2_HOST_NODE'] ?? 'D:/Programs/nodejs/node.exe');
    expect(node.existsSync(), isTrue, reason: 'C2_HOST_NODE must identify a real Node');
    node.copySync('${base.path}/libnode.so');
    File('${base.path}/cli.js').writeAsStringSync(
        'console.log(process.env.NODE_OPTIONS ?? "NONE");');
    final result = await service.piVersion();
    expect(result['error'], isNull);
    expect(result['version'], '--max-old-space-size=1024');
  });
}
