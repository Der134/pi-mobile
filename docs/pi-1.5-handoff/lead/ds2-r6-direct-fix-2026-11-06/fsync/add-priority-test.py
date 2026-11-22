from pathlib import Path
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'assetgate/app'
p=root/'test/runtime/engine_lifecycle_test.dart'
s=p.read_text(encoding='utf-8')
anchor="  test('marker_failure_does_not_roll_back_running', () async {"
assert s.count(anchor)==1
test="""  test('asset_gate_install_must_not_preempt_real_settings_in_start', () async {
    f.startup.supportGate = Completer<void>();
    final service = EngineService(launcher: f.launcher, startupIo: f.startup, platform: f.native);
    final starting = outcome(service.start());
    await f.startup.supportEntered.future.timeout(const Duration(seconds: 5));
    final installing = outcome(service.installEngineAssets());
    f.release(f.startup.supportGate);
    final startResult = await starting.timeout(const Duration(seconds: 10));
    final installResult = await installing.timeout(const Duration(seconds: 10));
    expect('$startResult', isNot(contains('资产操作正在进行')),
        reason: 'install requested after starting must not interfere with settings reads in the earlier start');
    expect(installResult, isA<RpcException>());
    expect(f.startup.assetCalls, 0);
  });

"""
p.write_text(s.replace(anchor,test+anchor),encoding='utf-8')
print('production settings path priority test added')
