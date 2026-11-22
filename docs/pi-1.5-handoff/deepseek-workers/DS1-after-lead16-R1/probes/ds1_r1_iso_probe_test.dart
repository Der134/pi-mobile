
// DS1-after-lead16-R1 controlled probe (NOT a product test, NOT a real asset run).
// Purpose: show package:test semantics - when a case's own budget expires while its
// async install work is still pending, does the NEXT case in the same process read the
// same in-process installation state?
// The seam only shortens the wait (env DS1_ISO_INSTALL_MS / DS1_ISO_BUDGET_MS); this is
// framework-timing evidence, not real asset timing and not a device result.
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

bool installing = false; // same shape as the product's in-process install guard
int writesDuringInstall = 0;

Directory isoRoot() {
  final root = Platform.environment['DS1_ISO_ROOT'];
  if (root == null || root.isEmpty) {
    throw StateError('DS1_ISO_ROOT missing');
  }
  return Directory(root);
}

int envInt(String key, int fallback) {
  final raw = Platform.environment[key];
  if (raw == null) return fallback;
  return int.tryParse(raw) ?? fallback;
}

String leaf(String path) => path.split(RegExp(r'[\\/]')).last;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final installMs = envInt('DS1_ISO_INSTALL_MS', 6000);
  final budgetMs = envInt('DS1_ISO_BUDGET_MS', 1500);
  final phase = Platform.environment['DS1_ISO_PHASE'] ?? 'iso';
  final support = Directory(isoRoot().path + '/' + phase + '/support');
  final staging = Directory(support.path + '/.engine-assets-staging');
  final lock = File(support.path + '/.engine-assets.lock');
  final settings = File(support.path + '/settings.json');

  Future<void> runInstall() async {
    installing = true;
    staging.createSync(recursive: true);
    lock.writeAsStringSync('held-by-' + phase);
    const total = 6;
    for (var i = 1; i <= total; i++) {
      File(staging.path + '/chunk' + i.toString() + '.bin')
          .writeAsStringSync('chunk-' + i.toString(), flush: true);
      writesDuringInstall++;
      await Future<void>.delayed(Duration(milliseconds: installMs ~/ total));
    }
    installing = false;
    staging.deleteSync(recursive: true);
    lock.deleteSync();
    settings.writeAsStringSync('{"sentinel":42,"installed":true}');
  }

  test('installer overruns its own budget and keeps running afterwards', () async {
    support.createSync(recursive: true);
    settings.writeAsStringSync('{"sentinel":42}');
    File(isoRoot().path + '/' + phase + '/timed-out-case.json').writeAsStringSync(
        jsonEncode(<String, Object?>{
      'phase': phase,
      'installMs': installMs,
      'budgetMs': budgetMs,
      'startedAt': DateTime.now().toIso8601String(),
      'settingsBefore': settings.readAsStringSync(),
    }));
    final future = runInstall();
    // This await is what the real unpacking cases do; the budget is smaller than the work.
    await future;
  }, timeout: Timeout(Duration(milliseconds: budgetMs)));

  test('next case reads the same installation state', () async {
    final observed = <String, Object?>{
      'phase': phase,
      'observedAt': DateTime.now().toIso8601String(),
      'inProcessGuardHeld': installing,
      'stagingDirExists': staging.existsSync(),
      'stagingFiles': staging.existsSync()
          ? staging.listSync().map((e) => leaf(e.path)).toList()
          : <String>[],
      'lockFileExists': lock.existsSync(),
      'lockContent': lock.existsSync() ? lock.readAsStringSync() : null,
      'settingsNow': settings.readAsStringSync(),
      'writesDuringInstall': writesDuringInstall,
      'sameProcess': true,
    };
    File(isoRoot().path + '/' + phase + '/next-case.json')
        .writeAsStringSync(jsonEncode(observed));
    // Pollution is the finding: the guard and the staging tree of the timed-out case
    // are still live in this process, so this case cannot claim "no other writer".
    expect(observed['inProcessGuardHeld'], isTrue,
        reason: 'timed-out install must still hold the in-process guard');
    expect(observed['stagingDirExists'], isTrue,
        reason: 'timed-out install must still have its staging tree');
    expect(observed['lockFileExists'], isTrue,
        reason: 'timed-out install must still hold its lock file');
  });
}
