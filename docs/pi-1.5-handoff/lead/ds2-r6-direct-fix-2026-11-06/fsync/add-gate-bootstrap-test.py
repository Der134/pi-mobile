from pathlib import Path
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'assetgate/app'
p=root/'test/runtime/engine_lifecycle_test.dart'
s=p.read_text(encoding='utf-8')
s=s.replace("import 'package:pipocket/engine_service.dart';", "import 'package:pipocket/engine_service.dart';\nimport 'package:pipocket/engine_setup.dart';")
old='  Completer<void>? assetGate;\n  bool failAsset = false;'
new='  Completer<void>? assetGate;\n  Completer<void>? prepareGate;\n  bool missingRuntime = false;\n  final prepareEntered = Completer<void>();\n  bool failAsset = false;'
assert s.count(old)==1
s=s.replace(old,new)
old="  @override Future<File> piCli() async => File('${root.path}/cli.js');"
new="""  @override Future<File> piCli() async {
    if (missingRuntime) throw const EngineAssetsNotInstalledException();
    return File('${root.path}/cli.js');
  }
  @override Future<void> prepareSettingsRuntime() async {
    if (prepareGate == null) return super.prepareSettingsRuntime();
    if (!prepareEntered.isCompleted) prepareEntered.complete();
    await prepareGate!.future;
    missingRuntime = false;
  }"""
assert s.count(old)==1
s=s.replace(old,new)
old='release(startup.supportGate); release(startup.libsGate); release(startup.assetGate); release(launcher.gate);'
new='release(startup.supportGate); release(startup.libsGate); release(startup.assetGate); release(startup.prepareGate); release(launcher.gate);'
assert s.count(old)==1
s=s.replace(old,new)
anchor="  test('marker_failure_does_not_roll_back_running', () async {"
assert s.count(anchor)==1
test="""  test('asset_gate_first_settings_prepare_reserves_lifecycle', () async {
    f.startup.missingRuntime = true;
    f.startup.prepareGate = Completer<void>();
    final service = EngineService(launcher: f.launcher, startupIo: f.startup, platform: f.native);
    final write = outcome(service.settingsTransaction(File('${f.root.path}/settings.json'), (_) => '{}'));
    await f.startup.prepareEntered.future.timeout(const Duration(seconds: 5));
    expect(await outcome(service.start()), isA<RpcException>());
    expect(await outcome(service.installEngineAssets()), isA<RpcException>());
    expect(f.launcher.processes, isEmpty);
    f.release(f.startup.prepareGate);
    expect(await write, isNotNull); // fake libnode cannot launch; gate must still release
    expect(service.canStart, isTrue);
  });

"""
p.write_text(s.replace(anchor,test+anchor),encoding='utf-8')
print('first settings bootstrap interleaving case prepared')
