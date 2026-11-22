import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';

import 'engine_lifecycle_test.dart' as fixture;
import 'settings_override.dart';

/// Red case for DS2-R10: a stop issued while a start preparation is still in
/// flight used to fail immediately with 准备未完成 even though the preparation
/// settled shortly after, leaving the service wedged in 'stopping' until a
/// manual 强制复位.
///
/// Contract asserted here: the cancelled start's preparation is waited for
/// inside the stop budget, so a preparation that settles in time yields a clean
/// stop; a preparation that outlives the budget still fails honestly.
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('stop waits for an in-flight start preparation within its budget', () async {
    final f = fixture.Fixture();
    try {
      f.startup.libsGate = Completer<void>();
      final starting = fixture.outcome(f.service.start());
      await f.startup.libsEntered.future.timeout(const Duration(seconds: 5));
      // Stop while the preparation is still gated.
      final stopping = fixture.outcome(f.service.stop());
      await fixture.tick(300);
      // Preparation settles well inside the stop budget.
      f.release(f.startup.libsGate);
      expect(await stopping, isNull,
          reason: 'a preparation that settles within the budget must not wedge the stop');
      expect(f.service.status.value, EngineStatus.stopped);
      expect(f.service.cleanupError.value, isNull);
      expect(await starting, isA<RpcException>(),
          reason: 'the cancelled start must report its own cancellation');
    } finally {
      await f.dispose();
    }
  });

  test('a preparation that outlives the budget still fails honestly', () async {
    final f = fixture.Fixture();
    try {
      f.startup.libsGate = Completer<void>();
      final starting = fixture.outcome(f.service.start());
      await f.startup.libsEntered.future.timeout(const Duration(seconds: 5));
      final stopping = fixture.outcome(f.service.stop());
      final failure = await stopping;
      expect('$failure', contains('准备未完成'));
      expect(f.service.status.value, EngineStatus.stopping);
      expect(f.service.cleanupError.value, isNotNull);
      f.release(f.startup.libsGate);
      await fixture.tick(200);
      expect(f.service.status.value, EngineStatus.stopping);
      expect(await fixture.outcome(f.service.forceReset()), isNull);
      expect(f.service.status.value, EngineStatus.stopped);
      await starting;
    } finally {
      await f.dispose();
    }
  });
}
