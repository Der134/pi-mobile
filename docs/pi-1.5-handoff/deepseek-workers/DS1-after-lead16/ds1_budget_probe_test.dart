import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_setup.dart';

// MEASUREMENT PROBE ONLY — not a product patch and not a test to merge.
// Same real entry points and same declared fixture boundary as
// test/host/leader_settings_closeout_test.dart "first save prepares bundled runtime then
// takes the common lock", but with NO 120 s gate, so the true duration of the real
// first-save path on the frozen asset16 trees can be measured and phased.
// env: DS1_PROBE_ROOT (contains repo/app + fixtures), DS1_PROBE_OUT (json sink)

class Paths extends PathProviderPlatform {
  Paths(this.path);
  final String path;
  @override Future<String?> getApplicationSupportPath() async => path;
}

class Native extends EnginePlatform {
  Native(this.path);
  final String path;
  @override Future<String> nativeLibraryDir() async => path;
}

Map<String, Object?> treeStats(Directory d) {
  var files = 0, dirs = 0, bytes = 0;
  if (!d.existsSync()) return {'exists': false};
  for (final e in d.listSync(recursive: true, followLinks: false)) {
    if (e is Directory) { dirs++; continue; }
    if (e is File) { files++; try { bytes += e.lengthSync(); } on FileSystemException {} }
  }
  return {'exists': true, 'files': files, 'dirs': dirs, 'bytes': bytes};
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final root = Directory(Platform.environment['DS1_PROBE_ROOT']!);
  final fixtures = Directory('${root.path}/fixtures');
  final sink = File(Platform.environment['DS1_PROBE_OUT']!);
  final config = jsonDecode(File('${fixtures.path}/cases.json').readAsStringSync()) as Map;
  final manifest = jsonEncode({'assetVersion': 14, 'piVersion': config['piVersion']});
  final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
  final originalPaths = PathProviderPlatform.instance;
  messenger.setMockMethodCallHandler(const MethodChannel('pipocket/native'),
      (call) async => '${fixtures.path}/native');
  messenger.setMockMessageHandler('flutter/assets', (data) async {
    final key = utf8.decode(data!.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes));
    if (key == 'assets/engine/pi.tgz' || key == 'assets/engine/npm.tgz') {
      final bytes = File('${root.path}/repo/app/${key}').readAsBytesSync();
      return ByteData.view(bytes.buffer, bytes.offsetInBytes, bytes.lengthInBytes);
    }
    if (key.startsWith('assets/engine/') && key.contains('.so')) {
      final bytes = File(key).readAsBytesSync();
      return ByteData.view(bytes.buffer, bytes.offsetInBytes, bytes.lengthInBytes);
    }
    final value = switch (key) {
      'assets/engine/engine_manifest.json' => manifest,
      'assets/engine/settings.json' => '{"thinkingLevel":"off"}',
      'assets/engine/models-store.json' => '{}',
      _ => null,
    };
    if (value == null) return null;
    return ByteData.view(Uint8List.fromList(utf8.encode(value)).buffer);
  });
  tearDownAll(() {
    messenger.setMockMessageHandler('flutter/assets', null);
    messenger.setMockMethodCallHandler(const MethodChannel('pipocket/native'), null);
    PathProviderPlatform.instance = originalPaths;
  });

  test('probe: real first-save duration and phases on frozen asset16', () async {
    final support = Directory('${root.path}/probe-first-save/support')..createSync(recursive: true);
    final settings = File('${support.path}/pihome/settings.json')..createSync(recursive: true);
    settings.writeAsStringSync('{"sentinel":42}');
    PathProviderPlatform.instance = Paths(support.path);
    final service = EngineService(platform: Native('${fixtures.path}/native'));

    final timeline = <Map<String, Object?>>[];
    final sw = Stopwatch()..start();
    final seen = <String>{};
    void mark(String phase, [Map<String, Object?>? extra]) {
      timeline.add({'phase': phase, 'tMs': sw.elapsedMilliseconds,
        'wall': DateTime.now().toIso8601String(), ...?extra});
    }
    void once(String name, bool Function() cond) {
      if (seen.contains(name)) return;
      if (cond()) { seen.add(name); mark(name); }
    }
    String? stagingPath() {
      if (!support.existsSync()) return null;
      for (final e in support.listSync(followLinks: false)) {
        final base = e.path.split(Platform.pathSeparator).last;
        if (base.startsWith('.engine-assets-staging-')) return e.path;
      }
      return null;
    }
    mark('before-transaction');
    expect(EngineSetup.hasRuntimeAssets(support), false);
    final timer = Timer.periodic(const Duration(milliseconds: 200), (_) {
      final st = stagingPath();
      once('libs-present', () => Directory('${support.path}/node_libs').existsSync());
      once('staging-created', () => st != null);
      once('pi-extracted', () => st != null && File('${st}/pi-apk/.installed').existsSync());
      once('npm-extracted', () => st != null && File('${st}/npm/.installed').existsSync());
      once('backup-created', () => support.listSync(followLinks: false).any(
          (e) => e.path.split(Platform.pathSeparator).last.startsWith('.engine-assets-old-')));
      once('dest-pi-apk', () => Directory('${support.path}/pi-apk').existsSync());
      once('dest-npm', () => Directory('${support.path}/npm').existsSync());
      once('active-marker', () => File('${support.path}/.engine-assets-active.json').existsSync());
      once('staging-gone', () => st == null);
      once('helper-lock-held', () => Directory('${settings.path}.lock').existsSync());
      once('settings-committed', () => settings.readAsStringSync().contains('appProbe'));
    });
    Object? error;
    try {
      await service.settingsTransaction(settings, (text) {
        final v = jsonDecode(text!) as Map<String, dynamic>;
        v['appProbe'] = 1;
        return jsonEncode(v);
      });
      mark('transaction-returned');
    } catch (e, s) {
      error = e;
      mark('transaction-error', {'error': e.toString(),
          'stack': s.toString().split('\n').take(6).join(' | ')});
    }
    timer.cancel();
    mark('after-transaction');
    final status = await EngineSetup.assetsStatus();
    final result = <String, Object?>{
      'scope': 'MEASUREMENT PROBE; frozen asset16 pi.tgz/npm.tgz installed by the real '
          'EngineService.settingsTransaction + real EngineSetup + real Node proper-lockfile '
          'helper; fake path/native/APK-manifest host boundary; no resident engine, no model '
          'request, no user files',
      'totalMs': sw.elapsedMilliseconds,
      'errorType': error?.runtimeType.toString(),
      'error': error?.toString(),
      'settings': settings.readAsStringSync(),
      'runtimeAssets': EngineSetup.hasRuntimeAssets(support),
      'installed': status.installed,
      'lockDirLeft': Directory('${settings.path}.lock').existsSync(),
      'modelsStoreWritten': File('${support.path}/pihome/models-store.json').existsSync(),
      'treeSupport': treeStats(support),
      'treePiApk': treeStats(Directory('${support.path}/pi-apk')),
      'treeNpm': treeStats(Directory('${support.path}/npm')),
      'treeLibs': treeStats(Directory('${support.path}/node_libs')),
      'timeline': timeline,
    };
    sink.writeAsStringSync(jsonEncode(result));
    expect(error, null, reason: 'probe must complete the real first save');
    expect(jsonDecode(settings.readAsStringSync()), {'sentinel': 42, 'appProbe': 1});
    expect(status.installed, true);
  }, timeout: const Timeout(Duration(minutes: 30)));
}
