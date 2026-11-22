import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';

import 'engine_lifecycle_test.dart' as fixture;
import 'settings_override.dart';

/// Red case for DS2-R9: a slow foreground-service completion used to be
/// reported as 清理超时 because the stop budget for that side effect was capped at
/// one second, while the Android completion contract answers within 2000 ms.
///
/// Contract asserted here: the engine process cleanup is already confirmed, so
/// a platform stop that settles within its own documented window must end in a
/// clean stop instead of a false cleanup error.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('slow stopForeground completion still reports a clean stop', () async {
    final f = fixture.Fixture();
    try {
      await f.service.start();
      expect(f.service.isRunning, isTrue);
      f.native.stopGate = Completer<void>();
      final stopping = fixture.outcome(f.service.stop());
      await f.native.stopEntered.future.timeout(const Duration(seconds: 5));
      // Longer than the old one-second effect budget, inside the platform's
      // own two-second completion window plus margin.
      await fixture.tick(1200);
      f.release(f.native.stopGate);
      expect(await stopping, isNull,
          reason: 'a settled foreground stop must not surface as 清理超时');
      expect(f.service.status.value, EngineStatus.stopped);
      expect(f.native.active, isFalse);
      expect(f.service.cleanupError.value, isNull);
    } finally {
      await f.dispose();
    }
  });
}
