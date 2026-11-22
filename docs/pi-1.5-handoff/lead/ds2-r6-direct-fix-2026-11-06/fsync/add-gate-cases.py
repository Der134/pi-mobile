from pathlib import Path
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'assetgate/app'
p=root/'test/runtime/engine_lifecycle_test.dart'
s=p.read_text(encoding='utf-8')
anchor='  Completer<void>? supportGate;\n  Completer<void>? libsGate;'
assert s.count(anchor)==1
s=s.replace(anchor,'  Completer<void>? supportGate;\n  Completer<void>? libsGate;\n  Completer<void>? assetGate;\n  bool failAsset = false;\n  int assetCalls = 0;\n  final assetEntered = Completer<void>();')
anchor='  @override Future<void> extractNpm() async {}\n}'
assert s.count(anchor)==1
s=s.replace(anchor,"""  @override Future<void> extractNpm() async {}
  @override Future<void> installEngineAssets({bool force = false, void Function(int)? onProgress}) async {
    assetCalls++;
    if (!assetEntered.isCompleted) assetEntered.complete();
    if (assetGate != null) await assetGate!.future;
    if (failAsset) throw StateError('controlled install failure');
  }
  @override Future<int> resetEngineAssets({void Function(int)? onProgress}) async {
    await installEngineAssets(onProgress: onProgress);
    return 0;
  }
}""")
anchor="  test('marker_failure_does_not_roll_back_running', () async {"
assert s.count(anchor)==1
tests="""  test('asset_gate_install_reservation_blocks_start_and_second_install', () async {
    f.startup.assetGate = Completer<void>();
    final install = outcome(f.service.installEngineAssets());
    await f.startup.assetEntered.future;
    expect(f.startup.assetCalls, 1);
    expect(await outcome(f.service.start()), isA<RpcException>());
    expect(await outcome(f.service.stop()), isA<RpcException>());
    expect(await outcome(f.service.restart()), isA<RpcException>());
    expect(f.service.status.value.name, 'stopped');
    expect((await f.service.piVersion())['error'], contains('资产操作'));
    expect(await f.service.refreshAssetsReady(), isFalse);
    expect(await outcome(f.service.installEngineAssets()), isA<RpcException>());
    expect(f.launcher.processes, isEmpty);
    f.release(f.startup.assetGate);
    expect(await install, isNull);
    await f.service.start();
    expect(f.service.isRunning, isTrue);
  });

  test('asset_gate_starting_refuses_install_without_calling_installer', () async {
    f.startup.supportGate = Completer<void>();
    final start = outcome(f.service.start());
    await f.startup.supportEntered.future;
    final install = outcome(f.service.installEngineAssets());
    f.release(f.startup.supportGate);
    expect(await start, isNull);
    expect(await install, isA<RpcException>());
    expect(f.startup.assetCalls, 0);
    expect(f.service.isRunning, isTrue);
  });

  test('asset_gate_failure_releases_and_reader_blocks_both_mutations', () async {
    f.startup.failAsset = true;
    expect(await outcome(f.service.installEngineAssets()), isA<StateError>());
    f.startup.failAsset = false;
    final hold = Completer<void>();
    final reading = f.service.withAssetRead(() => hold.future);
    expect(await outcome(f.service.installEngineAssets()), isA<RpcException>());
    expect(await outcome(f.service.resetEngineAssets()), isA<RpcException>());
    hold.complete();
    await reading;
    await f.service.installEngineAssets();
    await f.service.start();
    expect(f.service.isRunning, isTrue);
  });

  test('asset_gate_cleanup_unknown_refuses_install_until_force_reset', () async {
    await f.service.start();
    final p = f.launcher.processes.single..killExits = false;
    expect(await outcome(f.service.stop()), isA<RpcException>());
    expect(f.service.status.value.name, 'stopping');
    expect(await outcome(f.service.installEngineAssets()), isA<RpcException>());
    expect(f.startup.assetCalls, 0);
    p.killExits = true; p.finish();
    await f.service.forceReset();
    await f.service.installEngineAssets();
    expect(f.startup.assetCalls, 1);
  });

"""
s=s.replace(anchor,tests+anchor)
s=s.replace('release(startup.supportGate); release(startup.libsGate); release(launcher.gate);',
            'release(startup.supportGate); release(startup.libsGate); release(startup.assetGate); release(launcher.gate);')
p.write_text(s,encoding='utf-8')
print('four controlled concurrency and failure scenarios added')
