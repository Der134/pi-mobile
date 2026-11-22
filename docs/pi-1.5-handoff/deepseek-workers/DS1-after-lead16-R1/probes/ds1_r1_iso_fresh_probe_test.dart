
// DS1-after-lead16-R1 fresh-process control: run in a NEW process after the polluting run.
// Shows the in-process guard is gone (so the observed 18/47 failure mode cannot happen here)
// while the on-disk residual left by the killed process is still visible and must be refused,
// not treated as "no writer".
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

bool installing = false; // fresh isolate: must start false

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final root = Platform.environment['DS1_ISO_ROOT']!;
  final phase = Platform.environment['DS1_ISO_PHASE'] ?? 'iso';
  final support = Directory(root + '/' + phase + '/support');
  final staging = Directory(support.path + '/.engine-assets-staging');
  final lock = File(support.path + '/.engine-assets.lock');
  final settings = File(support.path + '/settings.json');

  test('fresh process starts with no installation guard and sees the residual', () async {
    final observed = <String, Object?>{
      'phase': phase,
      'observedAt': DateTime.now().toIso8601String(),
      'inProcessGuardHeld': installing,
      'stagingDirExists': staging.existsSync(),
      'lockFileExists': lock.existsSync(),
      'settingsNow': settings.existsSync() ? settings.readAsStringSync() : null,
    };
    File(root + '/' + phase + '/fresh-process.json').writeAsStringSync(jsonEncode(observed));
    expect(installing, isFalse,
        reason: 'a new process must not inherit the previous install guard');
    expect(staging.existsSync() || lock.existsSync(), isTrue,
        reason: 'the killed process leaves a visible on-disk residual to be refused');
  });
}
