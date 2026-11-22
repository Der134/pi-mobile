from pathlib import Path
import shutil
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'assetgate/app'
target=root/'restart-review/app'
target.mkdir(parents=True)
for name in ('lib','assets','test'):shutil.copytree(source/name,target/name)
for name in ('pubspec.yaml','pubspec.lock','analysis_options.yaml'):shutil.copyfile(source/name,target/name)
(target/'.dart_tool').mkdir()
for name in ('package_config.json','package_graph.json'):shutil.copyfile(source/'.dart_tool'/name,target/'.dart_tool'/name)
p=target/'test/runtime/engine_lifecycle_test.dart'
s=p.read_text(encoding='utf-8')
anchor="  test('marker_failure_does_not_roll_back_running', () async {"
assert s.count(anchor)==1
test="""  test('asset_gate_restart_keeps_priority_over_synchronous_install', () async {
    final launcher = PipeLauncher();
    final service = EngineService(settingsTransactionOverride: skipSettingsTransaction,
        launcher: launcher, startupIo: f.startup, platform: f.native);
    Future<Object?>? installation;
    var invoked = false;
    void onStatus() {
      if (!invoked && service.status.value.name == 'stopped') {
        invoked = true;
        installation = outcome(service.installEngineAssets());
      }
    }
    try {
      await service.start();
      service.status.addListener(onStatus);
      final restart = await outcome(service.restart());
      service.status.removeListener(onStatus);
      final install = await installation!.timeout(const Duration(seconds: 8));
      expect(restart, isNull, reason: 'restart reserved lifecycle before listener requested install');
      expect(install, isA<RpcException>());
      expect(f.startup.assetCalls, 0);
      expect(service.isRunning, isTrue);
    } finally {
      service.status.removeListener(onStatus);
      await outcome(service.stop());
    }
  }, timeout: const Timeout(Duration(minutes: 1)));

"""
p.write_text(s.replace(anchor,test+anchor),encoding='utf-8')
print(target)
