// PROBE COPY (DS1-after-lead16-R1): identical to app/test/host/leader_settings_closeout_test.dart
// except that the first case's own budget comes from DS1_ISO_BUDGET_SEC so the real asset16
// install can be made to outlive its budget in seconds instead of minutes. No assertion changed.
// This is framework-timing evidence with the real product path, not a device or performance result.
import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_asset_transaction.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_setup.dart';
import 'package:pipocket/settings_manager.dart';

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

void copyTree(Directory from, Directory to) {
  to.createSync(recursive: true);
  for (final entry in from.listSync(recursive: true, followLinks: false)) {
    final path = '${to.path}${entry.path.substring(from.path.length)}';
    if (entry is Directory) Directory(path).createSync(recursive: true);
    if (entry is File) {
      File(path).parent.createSync(recursive: true);
      entry.copySync(path);
    }
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final root = Directory(Platform.environment['DS1_CLOSEOUT_ROOT']!);
  final fixtures = Directory('${root.path}/fixtures');
  final node = Platform.environment['DS1_CLOSEOUT_NODE']!;
  final phase = Platform.environment['DS1_CLOSEOUT_PHASE']!;
  final config = jsonDecode(File('${fixtures.path}/cases.json').readAsStringSync()) as Map;
  final validManifest = jsonEncode({'assetVersion': 13, 'piVersion': config['piVersion']});
  var manifest = validManifest;
  final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
  final originalPaths = PathProviderPlatform.instance;
  final originalNative = const MethodChannel('pipocket/native');
  messenger.setMockMethodCallHandler(originalNative,
      (call) async => '${fixtures.path}/native');
  messenger.setMockMessageHandler('flutter/assets', (data) async {
    final key = utf8.decode(data!.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes));
    if (key == 'assets/engine/pi.tgz' || key == 'assets/engine/npm.tgz') {
      final bytes = File('${root.path}/repo/app/$key').readAsBytesSync();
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
    final bytes = Uint8List.fromList(utf8.encode(value));
    return ByteData.view(bytes.buffer);
  });
  tearDownAll(() {
    messenger.setMockMessageHandler('flutter/assets', null);
    messenger.setMockMethodCallHandler(originalNative, null);
    PathProviderPlatform.instance = originalPaths;
  });

  Directory prepare(String name, String settings) {
    final support = Directory('${root.path}/$phase-$name/support');
    copyTree(Directory('${fixtures.path}/pristine/pi-apk'), Directory('${support.path}/pi-apk'));
    copyTree(Directory('${fixtures.path}/pristine/npm'), Directory('${support.path}/npm'));
    File('${fixtures.path}/pristine/marker-valid.json')
        .copySync('${support.path}/.engine-assets-active.json');
    final home = Directory('${support.path}/pihome')..createSync(recursive: true);
    File('${home.path}/models-store.json').writeAsStringSync('{}');
    File('${home.path}/settings.json').writeAsStringSync(settings);
    PathProviderPlatform.instance = Paths(support.path);
    return support;
  }

  Future<void> held(String name, String initial,
      Future<Map<String, Object?>> Function(Directory, File, bool Function()) action) async {
    final support = prepare(name, initial);
    final settings = File('${support.path}/pihome/settings.json');
    final flag = File('${support.parent.path}/holder.flag');
    final holder = await Process.start(node, [
      '${fixtures.path}/holder.mjs', '${support.path}/pi-apk/dist/core/settings-manager.js',
      settings.path, flag.path, '4000',
    ]);
    final stdoutDone = holder.stdout.drain<void>();
    final stderrDone = holder.stderr.transform(utf8.decoder).join();
    var exited = false;
    final exitFuture = holder.exitCode.then((value) { exited = true; return value; });
    final limit = DateTime.now().add(const Duration(seconds: 8));
    try {
      while (!flag.existsSync() && !exited && DateTime.now().isBefore(limit)) {
        await Future<void>.delayed(const Duration(milliseconds: 10));
      }
      expect(flag.existsSync(), true);
      expect(Directory('${settings.path}.lock').existsSync(), true);
      final proof = await action(support, settings, () => !exited);
      proof['holderExit'] = await exitFuture;
      await stdoutDone;
      proof['holderStderr'] = await stderrDone;
      proof['after'] = settings.readAsStringSync();
      proof['scope'] = 'Actual archived pi holder, actual public EngineSetup/EngineService APIs; fake path/native/APK manifest host boundary; no device or user files';
      File('${root.path}/$phase-$name-proof.json').writeAsStringSync(jsonEncode(proof));
      print('OBSERVATION ${jsonEncode(proof)}');
      expect(proof['holderExit'], 0);
      expect(proof['bytesUnchangedDuringLock'], true);
      if (name == 'migration') {
        final after = jsonDecode(settings.readAsStringSync()) as Map;
        expect(after['realPiWriter'], 1);
        expect(after.containsKey('defaultProvider'), false);
        expect(after.containsKey('defaultModel'), false);
      }
    } finally {
      if (!exited) holder.kill();
    }
  }

  test('reset quarantine is existing runtime, never first installation', () async {
    await held('quarantine', '{"sentinel":42}', (support, settings, alive) async {
      final quarantine = await EngineAssetTransaction().forceResetBundle(support);
      final before = settings.readAsStringSync();
      Object? error;
      final service = EngineService(platform: Native('${fixtures.path}/native'));
      try {
        await service.settingsTransaction(settings, (text) {
          final value = jsonDecode(text!) as Map<String, dynamic>;
          value['appProbe'] = 1;
          return jsonEncode(value);
        });
      } catch (e) { error = e; }
      return {
        'quarantineExists': quarantine.existsSync(),
        'runtimeDetected': EngineSetup.hasRuntimeAssets(support),
        'saveError': error?.toString(),
        'holderStillAlive': alive(),
        'lockStillExists': Directory('${settings.path}.lock').existsSync(),
        'bytesUnchangedDuringLock': before == settings.readAsStringSync(),
        'during': settings.readAsStringSync(),
      };
    });
  }, timeout: const Timeout(Duration(seconds: 90)));

  test('legacy factory migration joins the actual pi settings lock', () async {
    await held('migration', '{"sentinel":42,"defaultProvider":"deepseek","defaultModel":"deepseek-v4-flash"}',
        (support, settings, alive) async {
      final before = settings.readAsStringSync();
      Object? error;
      var completed = false;
      final work = EngineSetup.extractPi().then((_) { completed = true; },
          onError: (Object e, StackTrace _) { error = e; completed = true; });
      await Future<void>.delayed(const Duration(milliseconds: 450));
      final during = settings.readAsStringSync();
      final proof = <String, Object?>{
        'holderStillAlive': alive(), 'lockStillExists': Directory('${settings.path}.lock').existsSync(),
        'bytesUnchangedDuringLock': before == during,
        'migrationCompletedDuringLock': completed, 'during': during,
      };
      await work;
      proof['migrationError'] = error?.toString();
      expect(error, null);
      return proof;
    });
  }, timeout: const Timeout(Duration(seconds: 90)));

  test('initial settings and preservation use the same actual helper', () async {
    final support = prepare('initial-settings', '{"sentinel":42}');
    final settings = File('${support.path}/pihome/settings.json');
    await settings.delete();
    await SettingsManager.instance.ensureInitialSettings('{"thinkingLevel":"off"}');
    expect(jsonDecode(settings.readAsStringSync()), {'thinkingLevel': 'off'});
    settings.writeAsStringSync('{"sentinel":42,"defaultProvider":"user","defaultModel":"chosen"}');
    final user = settings.readAsStringSync();
    await SettingsManager.instance.ensureInitialSettings('{"thinkingLevel":"off"}');
    expect(settings.readAsStringSync(), user);
    settings.writeAsStringSync('{broken');
    await SettingsManager.instance.ensureInitialSettings('{"thinkingLevel":"off"}');
    expect(settings.readAsStringSync(), '{broken');
  }, timeout: const Timeout(Duration(seconds: 90)));

  test('first save prepares bundled runtime then takes the common lock', () async {
    final support = Directory('${root.path}/$phase-first-save/support')..createSync(recursive: true);
    final settings = File('${support.path}/pihome/settings.json')..createSync(recursive: true);
    settings.writeAsStringSync('{"sentinel":42}');
    PathProviderPlatform.instance = Paths(support.path);
    final service = EngineService(platform: Native('${fixtures.path}/native'));
    expect(EngineSetup.hasRuntimeAssets(support), false);
    await service.settingsTransaction(settings, (text) {
      final value = jsonDecode(text!) as Map<String, dynamic>;
      value['appProbe'] = 1;
      return jsonEncode(value);
    });
    expect(jsonDecode(settings.readAsStringSync()), {'sentinel': 42, 'appProbe': 1});
    expect((await EngineSetup.assetsStatus()).installed, true);
    expect(Directory('${settings.path}.lock').existsSync(), false);
    expect(File('${support.path}/pihome/models-store.json').existsSync(), false,
        reason: 'settings helper preparation must not recursively initialize home');
    File('${root.path}/$phase-first-save-proof.json').writeAsStringSync(jsonEncode({
      'runtimePrepared': EngineSetup.hasRuntimeAssets(support),
      'installed': (await EngineSetup.assetsStatus()).installed,
      'text': settings.readAsStringSync(),
      'engineStatus': service.status.value.name,
      'lockReleased': !Directory('${settings.path}.lock').existsSync(),
      'modelsStoreWritten': File('${support.path}/pihome/models-store.json').existsSync(),
      'scope': 'Actual bundled archives installed and actual proper-lockfile helper; fake path/native boundary; no resident engine/device/model request',
    }));
  }, timeout: Timeout(Duration(seconds: int.tryParse(Platform.environment['DS1_ISO_BUDGET_SEC'] ?? '') ?? 120)));

  test('first save fails closed if bundled runtime cannot be prepared', () async {
    final support = Directory('${root.path}/$phase-first-save-bad/support')..createSync(recursive: true);
    final settings = File('${support.path}/pihome/settings.json')..createSync(recursive: true);
    const before = '{"sentinel":42}';
    settings.writeAsStringSync(before);
    PathProviderPlatform.instance = Paths(support.path);
    manifest = '{not-json';
    (rootBundle as CachingAssetBundle).evict('assets/engine/engine_manifest.json');
    final service = EngineService(platform: Native('${fixtures.path}/native'));
    try {
      await expectLater(service.settingsTransaction(settings, (_) => '{"unsafe":true}'),
          throwsA(isA<StateError>()));
      expect(settings.readAsStringSync(), before);
    } finally {
      manifest = validManifest;
      (rootBundle as CachingAssetBundle).evict('assets/engine/engine_manifest.json');
    }
  });
}
