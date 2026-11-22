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
// Question (task item 5): after a real interruption of the install (the running process
// died mid-extraction, leaving .engine-assets-staging-* with no journal and no active
// marker), is the guard released at the real Future end and does a NEW attempt get
// polluted? Two modes, each in its own process:
//   mode=attempt : try the real first save on the orphan support, record what the user sees
//   mode=recover : run the public engine-page reset, then try the real first save again
// env: DS1_ORPHAN_ROOT, DS1_ORPHAN_SUPPORT, DS1_ORPHAN_MODE, DS1_ORPHAN_OUT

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

List<String> topLevel(Directory d) {
  if (!d.existsSync()) return <String>[];
  final names = d.listSync(followLinks: false)
      .map((e) => e.path.split(Platform.pathSeparator).last).toList();
  names.sort();
  return names;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final root = Directory(Platform.environment['DS1_ORPHAN_ROOT']!);
  final support = Directory(Platform.environment['DS1_ORPHAN_SUPPORT']!);
  final mode = Platform.environment['DS1_ORPHAN_MODE']!;
  final sink = File(Platform.environment['DS1_ORPHAN_OUT']!);
  final fixtures = Directory('${root.path}/fixtures');
  final config = jsonDecode(File('${fixtures.path}/cases.json').readAsStringSync()) as Map;
  final manifest = jsonEncode({'assetVersion': 14, 'piVersion': config['piVersion']});
  final messenger = TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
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
  });

  Future<Map<String, Object?>> attempt(String label) async {
    final settings = File('${support.path}/pihome/settings.json');
    final before = settings.readAsStringSync();
    PathProviderPlatform.instance = Paths(support.path);
    final service = EngineService(platform: Native('${fixtures.path}/native'));
    final sw = Stopwatch()..start();
    Object? error;
    StackTrace? trace;
    try {
      await service.settingsTransaction(settings, (text) {
        final v = jsonDecode(text ?? '{}') as Map<String, dynamic>;
        v['appProbe_$label'] = 1;
        return jsonEncode(v);
      });
    } catch (e, s) {
      error = e;
      trace = s;
    }
    sw.stop();
    return {
      'label': label,
      'ms': sw.elapsedMilliseconds,
      'errorType': error?.runtimeType.toString(),
      'error': error?.toString(),
      'firstFrames': trace.toString().split('\n').take(4).join(' | '),
      'bytesBefore': before,
      'bytesAfter': settings.readAsStringSync(),
      'bytesUnchanged': before == settings.readAsStringSync(),
      'lockDirLeft': Directory('${settings.path}.lock').existsSync(),
      'topLevel': topLevel(support),
      'runtimeAssets': EngineSetup.hasRuntimeAssets(support),
      'engineStatus': service.status.value.name,
      'lastError': service.lastError.value,
    };
  }

  test('probe: interrupted-install support stays honest and recoverable', () async {
    final report = <String, Object?>{
      'mode': mode,
      'scope': 'MEASUREMENT PROBE; same real EngineService/EngineSetup entry points and the '
          'real Node helper on a support left by a genuinely killed mid-install run; fake '
          'path/native/APK-manifest host boundary; no resident engine, no model request, '
          'no user files',
      'support': support.path,
      'beforeTopLevel': topLevel(support),
      'markerExists': File('${support.path}/.engine-assets-active.json').existsSync(),
      'journalExists': File('${support.path}/.engine-assets-journal.json').existsSync(),
      'stagingPresent': topLevel(support).any((n) => n.startsWith('.engine-assets-staging-')),
    };
    if (mode == 'recover') {
      // the engine page reaches this through the real path_provider; bind the same support
      // directory here before calling the public reset entry point
      PathProviderPlatform.instance = Paths(support.path);
      final sw = Stopwatch()..start();
      Object? resetError;
      int? retained;
      try {
        retained = await EngineSetup.resetEngineAssets();
      } catch (e) {
        resetError = e;
      }
      sw.stop();
      report['reset'] = {'ms': sw.elapsedMilliseconds,
        'errorType': resetError?.runtimeType.toString(), 'error': resetError?.toString(),
        'retainedQuarantines': retained,
        'topLevelAfterReset': topLevel(support),
        'markerAfterReset': File('${support.path}/.engine-assets-active.json').existsSync()};
    }
    report['attempt'] = await attempt(mode == 'recover' ? 'afterReset' : 'orphan');
    sink.writeAsStringSync(jsonEncode(report));
    print('PROBE_ORPHAN ' + jsonEncode(report));
    if (mode == 'recover') {
      final a = report['attempt'] as Map<String, Object?>;
      expect(a['errorType'], null, reason: 'reset must restore a working first save');
      expect(((a['bytesAfter'] as String?) ?? '').contains('appProbe_afterReset'), true);
    }
  }, timeout: const Timeout(Duration(minutes: 30)));
}
