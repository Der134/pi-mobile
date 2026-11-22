import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'engine_lifecycle_test.dart' as f;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('trace records request, response, single completion and pending cleanup', () async {
    final fx = f.Fixture();
    try {
      await fx.service.start();
      await fx.service.rpc({'type': 'get_state'});
      await f.tick(100);
      final file = File.fromUri(fx.root.uri.resolve('probe-c3-r3-rpc.jsonl'));
      expect(file.existsSync(), isTrue);
      final rows = file.readAsLinesSync().map((s) => jsonDecode(s) as Map<String, dynamic>).toList();
      final sent = rows.where((r) => r['phase'] == 'send' && r['raw'].toString().contains('get_state')).single;
      final id = sent['id'];
      final completed = rows.where((r) => r['phase'] == 'response' && r['id'] == id && r['completed'] == true).toList();
      expect(completed.length, 1);
      expect((completed.single['pendingIds'] as List).contains(id), isFalse);
      expect(rows.any((r) => r['phase'] == 'line' && r['raw'].toString().contains(id.toString())), isTrue);
      await fx.service.stop();
      final after = file.readAsLinesSync().map((s) => jsonDecode(s) as Map<String, dynamic>).toList();
      expect(after.any((r) => r['phase'] == 'pending-cleared' && (r['pendingIds'] as List).isEmpty), isTrue);
    } finally {
      await fx.dispose();
    }
  });
}
