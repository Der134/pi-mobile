from pathlib import Path
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'assetgate/app'
p=root/'test/runtime/engine_lifecycle_test.dart'
s=p.read_text(encoding='utf-8')
old="  final root = Directory.systemTemp.createTempSync('pipocket-lifecycle-case-');"
new="  final sandbox = Directory.systemTemp.createTempSync('pipocket-assetgate-case-');\n  late final root = Directory('${sandbox.path}${Platform.pathSeparator}support')..createSync();"
assert s.count(old)==1
s=s.replace(old,new)
old='    if (root.existsSync()) root.deleteSync(recursive: true);'
assert s.count(old)==1
s=s.replace(old,'    if (sandbox.existsSync()) sandbox.deleteSync(recursive: true);')
anchor="  test('marker_failure_does_not_roll_back_running', () async {"
assert s.count(anchor)==1
test="""  test('asset_gate_version_timeout_keeps_real_child_as_reader', () async {
    final node = File('D:/Programs/nodejs/node.exe');
    expect(node.existsSync(), isTrue);
    await node.copy('${f.root.path}/libnode.so');
    await File('${f.root.path}/cli.js').writeAsString(
        'setTimeout(() => console.log("test-version"), 24000);');
    final version = await f.service.piVersion();
    expect(version['version'], isNull);
    expect(version['error'], isNotNull);
    expect(await outcome(f.service.installEngineAssets()), isA<RpcException>());
    expect(f.startup.assetCalls, 0);
    await tick(6000);
    await f.service.installEngineAssets();
    expect(f.startup.assetCalls, 1);
  }, timeout: const Timeout(Duration(minutes: 2)));

"""
p.write_text(s.replace(anchor,test+anchor),encoding='utf-8')
print('real node version timeout ownership test and isolated test parent prepared')
