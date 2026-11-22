import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'engine_lifecycle_test.dart' as f;
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('diagnostic lifecycle records request, signal, exit and writer close', () async {
    final fx = f.Fixture();
    try {
      await fx.service.start();
      await fx.service.rpc({'type': 'get_state'});
      await fx.service.stop();
      final rows = File.fromUri(fx.root.uri.resolve('probe-c3-r3-rpc.jsonl'))
          .readAsLinesSync().map((s) => jsonDecode(s) as Map<String, dynamic>).toList();
      for (final phase in ['send','response','signal','process-exit','writer-close-begin','writer-close-ok']) {
        expect(rows.any((r) => r['phase'] == phase), isTrue, reason: phase);
      }
    } finally { await fx.dispose(); }
  });
}
