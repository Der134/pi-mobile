import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/lens_assets.dart';

class LockStartup extends EngineStartupIo {
  LockStartup(this.root, this.cli);
  final Directory root;
  final String cli;
  bool libsPrepared = false, lensRequested = false;
  @override Future<Directory> supportDir() async => root;
  @override Future<File> piCli() async => File(cli);
  @override Future<void> ensureLibs() async { libsPrepared = true; }
  @override Future<LensRuntime?> ensureLens(String nativeDir) async {
    lensRequested = true;
    throw StateError('LOCK_HELPER_MUST_NOT_PREPARE_LENS');
  }
}
class LockNative extends EnginePlatform {
  LockNative(this.path);
  final String path;
  @override Future<String> nativeLibraryDir() async => path;
  @override Future<void> stopForeground() async {}
}
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('settings helper prepares native dependencies and is independent of lens', () async {
    final root = Directory.systemTemp.createTempSync('lock-bootstrap-');
    final native = Directory('${root.path}/native')..createSync();
    File(Platform.environment['LOCK_BOOTSTRAP_NODE']!).copySync('${native.path}/libnode.so');
    final startup = LockStartup(root, Platform.environment['LOCK_BOOTSTRAP_ENGINE_CLI']!);
    final service = EngineService(startupIo: startup, platform: LockNative(native.path));
    final file = File('${root.path}/pihome/settings.json')..createSync(recursive: true);
    file.writeAsStringSync('{"sentinel":42}');
    try {
      Object? error;
      try {
        await service.settingsTransaction(file, (text) {
          final value = jsonDecode(text!) as Map<String, dynamic>;
          value['probeApp'] = true;
          return jsonEncode(value);
        });
      } catch (failure) { error = failure; }
      expect(error, isNull);
      expect(startup.libsPrepared, isTrue);
      expect(startup.lensRequested, isFalse);
      expect(jsonDecode(file.readAsStringSync()), {'sentinel':42, 'probeApp':true});
      expect(service.isRunning, isFalse);
    } finally {
      await service.stop();
      root.deleteSync(recursive: true);
    }
  });
}
