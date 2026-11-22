import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'engine_lifecycle_test.dart' as f;
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('diagnostic preserves structured captured delta and redacts credentials', () async {
    final fx = f.Fixture();
    try {
      await fx.service.start();
      final source = File(Platform.environment['C3_SUCCESS_TRACE']!).readAsLinesSync();
      final recorded = source.map((line) => jsonDecode(line) as Map<String, dynamic>)
        .where((row) => row['phase'] == 'line' && (row['raw'] as String).contains('toolcall_delta'))
        .map((row) => jsonDecode(row['raw'] as String) as Map<String, dynamic>)
        .firstWhere((row) => ((row['assistantMessageEvent'] as Map)['delta'] as String).isNotEmpty);
      fx.launcher.processes.single.emit(recorded);
      fx.launcher.processes.single.emit({'type': 'message_update', 'api_key': 'fake-C3-secret',
        'content': 'Bearer testC3Bearer sk-abcdefghijklmnop'});
      await f.tick();
      final rows = File.fromUri(fx.root.uri.resolve('probe-c3-r3-rpc.jsonl')).readAsLinesSync()
        .map((line) => jsonDecode(line) as Map<String, dynamic>).toList();
      final rawLines = rows.where((row) => row['phase'] == 'line')
        .map((row) => jsonDecode(row['raw'] as String) as Map<String, dynamic>).toList();
      final match = rawLines.where((row) => row['type'] == 'message_update' && row.containsKey('assistantMessageEvent')).single;
      expect((match['assistantMessageEvent'] as Map)['delta'], (recorded['assistantMessageEvent'] as Map)['delta']);
      final text = rows.map(jsonEncode).join('\n');
      for (final secret in ['fake-C3-secret', 'testC3Bearer', 'sk-abcdefghijklmnop']) {
        expect(text.contains(secret), isFalse, reason: secret);
      }
    } finally { await fx.dispose(); }
  });
}
