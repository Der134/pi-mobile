import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/lens_assets.dart';

import 'engine_lifecycle_test.dart' as helpers;

class LensStartup extends helpers.Startup {
  LensStartup(super.root);
  final lensEntered = Completer<void>();
  Completer<void>? lensGate;
  bool failLens = false;
  @override
  Future<LensRuntime?> ensureLens(String nativeDir) async {
    if (!lensEntered.isCompleted) lensEntered.complete();
    if (lensGate != null) await lensGate!.future;
    if (failLens) throw StateError('lens asset failure');
    return LensRuntime('${root.path}/managed', '${root.path}/managed-bin');
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late Directory base, support;
  late LensStartup startup;
  late helpers.Launcher launcher;
  late EngineService service;
  setUp(() {
    base = Directory.systemTemp.createTempSync('pipocket-lens-startup-');
    support = Directory('${base.path}/support')..createSync();
    File('${support.path}/libnode.so').writeAsStringSync('process boundary');
    File('${support.path}/cli.js').writeAsStringSync('// process boundary');
    startup = LensStartup(support);
    launcher = helpers.Launcher();
    service = EngineService(launcher: launcher, startupIo: startup, platform: helpers.Native(support));
  });
  tearDown(() async {
    if (startup.lensGate != null && !startup.lensGate!.isCompleted) startup.lensGate!.complete();
    await service.stop();
    for (final process in launcher.processes) { await process.dispose(); }
    base.deleteSync(recursive: true);
  });

  test('RPC uses verified managed package and tools while retaining user state and PATH', () async {
    File('${support.path}/engine_args.json').writeAsStringSync(jsonEncode({
      'env': {'PATH': '/user/bin', 'PI_LENS_HOME': '/user/state',
        'PIPOCKET_LENS_PACKAGE_ROOT': '/unverified', 'CUSTOM_ENV': 'preserved'},
    }));
    await service.start();
    final env = service.currentLaunchSpec!.env;
    expect(env['PIPOCKET_LENS_PACKAGE_ROOT'], '${support.path}/managed/npm/node_modules/pi-lens');
    expect(env['PIPOCKET_LENS_TOOLS_DIR'], '${support.path}/managed/tools');
    expect(env['TSSERVER_PATH'], '${support.path}/managed/tools/node_modules/typescript/lib/tsserver.js');
    expect(env['PI_LENS_DISABLE_TOOL_INSTALL'], '1');
    expect(env['PI_LENS_HOME'], '/user/state');
    expect(env['CUSTOM_ENV'], 'preserved');
    expect(env['PATH'], '${support.path}/managed-bin:${support.path}/bin:/user/bin');
    expect(service.currentLaunchSpec!.engineArgs.where((arg) => arg == '--extension'), isEmpty);
  });

  test('asset failure prevents any engine process', () async {
    startup.failLens = true;
    expect(await helpers.outcome(service.start()), isNotNull);
    expect(launcher.processes, isEmpty);
    expect(service.currentLaunchSpec, isNull);
  });

  test('stop retains unfinished asset preparation until explicit reset after it settles', () async {
    startup.lensGate = Completer<void>();
    final starting = helpers.outcome(service.start());
    await startup.lensEntered.future;
    final stopping = await helpers.outcome(service.stop()).timeout(const Duration(seconds: 4));
    expect(stopping.toString(), contains('准备未完成'));
    startup.lensGate!.complete();
    expect(await starting, isNotNull);
    expect(launcher.processes, isEmpty);
    await service.forceReset();
    expect(service.status.value.name, 'stopped');
  });

  test('one-shot CLI receives the same managed environment through a real host Node', () async {
    final node = File(Platform.environment['C2_HOST_NODE'] ?? 'D:/Programs/nodejs/node.exe');
    checkNode() => expect(node.existsSync(), isTrue, reason: 'C2_HOST_NODE must identify a real Node');
    checkNode();
    node.copySync('${support.path}/libnode.so');
    File('${support.path}/cli.js').writeAsStringSync('console.log(JSON.stringify({root:process.env.PIPOCKET_LENS_PACKAGE_ROOT,tools:process.env.PIPOCKET_LENS_TOOLS_DIR,ts:process.env.TSSERVER_PATH,path:process.env.PATH,home:process.env.PI_LENS_HOME??null}));');
    final result = await service.piVersion();
    expect(result['error'], isNull);
    final observed = jsonDecode(result['version']!) as Map<String, dynamic>;
    expect(observed['root'], '${support.path}/managed/npm/node_modules/pi-lens');
    expect(observed['tools'], '${support.path}/managed/tools');
    expect(observed['ts'], '${support.path}/managed/tools/node_modules/typescript/lib/tsserver.js');
    expect(observed['path'], startsWith('${support.path}/managed-bin:${support.path}/bin:'));
  });
}
