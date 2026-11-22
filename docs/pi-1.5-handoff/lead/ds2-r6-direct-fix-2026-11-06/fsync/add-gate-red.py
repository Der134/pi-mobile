from pathlib import Path
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
path=root/'assetgate/app/test/runtime/engine_lifecycle_test.dart'
text=path.read_text(encoding='utf-8')
anchor="  test('marker_failure_does_not_roll_back_running', () async {"
assert text.count(anchor)==1
test="""  test('install_page_rejects_while_real_engine_service_running', () async {
    final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
    messenger.setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (call) async => f.root.path);
    final page = EngineViewModel(service: f.service);
    try {
      await f.service.start();
      expect(f.service.isRunning, isTrue);
      await page.installAssets();
      expect(Directory('${f.root.path}/pi-apk').existsSync(), isFalse,
          reason: 'install must not mutate runtime assets while engine is running');
      expect(page.installMsg, contains('失败'));
    } finally {
      page.dispose();
      messenger.setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), null);
    }
  }, timeout: const Timeout(Duration(minutes: 5)));

"""
path.write_text(text.replace(anchor,test+anchor),encoding='utf-8')
print('real page entry test added in isolated tree')
