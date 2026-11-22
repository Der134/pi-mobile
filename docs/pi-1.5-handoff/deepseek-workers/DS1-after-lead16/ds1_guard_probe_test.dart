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
// Question (leader OPEN-ITEM HOST-FIRST-SAVE): is the follow-up failure a NEW lock defect,
// or is it the *same isolate* still running an unfinished real install when the next case
// starts after the previous case's 120 s gate expired?
// One process, three fresh supports, three transactions:
//   A = started and deliberately NOT awaited (simulates an abandoned timed-out case)
//   B = attempted ~3 s later in the same isolate while A is still installing
//   C = attempted after A's real Future finished
// env: DS1_PROBE_ROOT, DS1_PROBE_OUT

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

Directory? stagingOf(Directory support) {
  if (!support.existsSync()) return null;
  for (final e in support.listSync(followLinks: false)) {
    final base = e.path.split(Platform.pathSeparator).last;
    if (base.startsWith('.engine-assets-staging-')) return e as Directory;
  }
  return null;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final root = Directory(Platform.environment['DS1_PROBE_ROOT']!);
  final fixtures = Directory('${root.path}/fixtures');
  final sink = File(Platform.environment['DS1_PROBE_OUT']!);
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

  test('probe: install guard lifetime across abandoned and awaited transactions', () async {
    final t0 = DateTime.now();
    final swAll = Stopwatch()..start();
    final supportA = Directory('${root.path}/probeA/support')..createSync(recursive: true);
    final supportB = Directory('${root.path}/probeB/support')..createSync(recursive: true);
    final supportC = Directory('${root.path}/probeC/support')..createSync(recursive: true);

    // A: start the real first save but do not await it in this test body.
    PathProviderPlatform.instance = Paths(supportA.path);
    final settingsA = File('${supportA.path}/pihome/settings.json')..createSync(recursive: true);
    settingsA.writeAsStringSync('{"sentinel":42}');
    final serviceA = EngineService(platform: Native('${fixtures.path}/native'));
    final swA = Stopwatch()..start();
    final futureA = serviceA.settingsTransaction(settingsA, (text) {
      final v = jsonDecode(text!) as Map<String, dynamic>;
      v['appProbe_A'] = 1;
      return jsonEncode(v);
    }).then<Object?>((_) => null, onError: (Object e, StackTrace _) => e);

    await Future<void>.delayed(const Duration(seconds: 3));
    final guardSeenAtMs = swA.elapsedMilliseconds;
    final stagingAtProbe = stagingOf(supportA) != null;

    // B: another fresh support, same isolate, while A is still installing.
    PathProviderPlatform.instance = Paths(supportB.path);
    final settingsB = File('${supportB.path}/pihome/settings.json')..createSync(recursive: true);
    settingsB.writeAsStringSync('{"sentinel":42}');
    final serviceB = EngineService(platform: Native('${fixtures.path}/native'));
    final swB = Stopwatch()..start();
    Object? errorB;
    try {
      await serviceB.settingsTransaction(settingsB, (text) {
        final v = jsonDecode(text!) as Map<String, dynamic>;
        v['appProbe_B'] = 1;
        return jsonEncode(v);
      });
    } catch (e) {
      errorB = e;
    }
    swB.stop();
    final bMs = swB.elapsedMilliseconds;
    final bText = settingsB.readAsStringSync();
    final bLock = Directory('${settingsB.path}.lock').existsSync();

    // Wait for A to finish for real and record when.
    final aError = await futureA;
    swA.stop();
    final aFinishedAtMs = swAll.elapsedMilliseconds;
    final aText = settingsA.readAsStringSync();

    // C: after A's real Future finished, a new transaction must succeed.
    PathProviderPlatform.instance = Paths(supportC.path);
    final settingsC = File('${supportC.path}/pihome/settings.json')..createSync(recursive: true);
    settingsC.writeAsStringSync('{"sentinel":42}');
    final serviceC = EngineService(platform: Native('${fixtures.path}/native'));
    final swC = Stopwatch()..start();
    Object? errorC;
    try {
      await serviceC.settingsTransaction(settingsC, (text) {
        final v = jsonDecode(text!) as Map<String, dynamic>;
        v['appProbe_C'] = 1;
        return jsonEncode(v);
      });
    } catch (e) {
      errorC = e;
    }
    swC.stop();

    final res = <String, Object?>{
      'scope': 'MEASUREMENT PROBE; real EngineService.settingsTransaction on three fresh '
          'supports in ONE isolate with frozen asset16; fake path/native/APK-manifest host '
          'boundary; no resident engine, no model request, no user files',
      'startedAt': t0.toIso8601String(),
      'A_guardSeenAtMs': guardSeenAtMs,
      'A_stagingPresentWhenBProbed': stagingAtProbe,
      'A_errorType': aError?.runtimeType.toString(),
      'A_error': aError?.toString(),
      'A_totalMs': swA.elapsedMilliseconds,
      'A_settingsAfter': aText,
      'A_finishedSinceProbeStartMs': aFinishedAtMs,
      'A_tree': treeStats(supportA),
      'B_errorType': errorB?.runtimeType.toString(),
      'B_error': errorB?.toString(),
      'B_ms': bMs,
      'B_settings': bText,
      'B_lockLeft': bLock,
      'C_errorType': errorC?.runtimeType.toString(),
      'C_error': errorC?.toString(),
      'C_ms': swC.elapsedMilliseconds,
      'C_settings': settingsC.readAsStringSync(),
      'C_tree': treeStats(supportC),
      'totalMs': swAll.elapsedMilliseconds,
    };
    sink.writeAsStringSync(jsonEncode(res));
    print('PROBE2 ' + jsonEncode(res));
  }, timeout: const Timeout(Duration(minutes: 30)));
}