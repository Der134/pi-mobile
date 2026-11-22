import 'dart:convert';
import 'dart:io';
import 'lib/chat_reducer.dart';

void main(List<String> args) {
  final frames = File(args.first).readAsLinesSync().map((s) => jsonDecode(s) as Map)
      .where((r) => r['phase'] == 'line')
      .map((r) => jsonDecode(r['raw']) as Map<String, dynamic>).toList();
  final result = <String, dynamic>{};
  for (final mode in ['normal', 'duplicate', 'reversed']) {
    final reducer = ChatReducer();
    final input = List<Map<String, dynamic>>.of(frames);
    if (mode == 'reversed') {
      for (final id in ['c1-r2-1-A', 'c1-r2-1-B', 'c1-r2-1-C']) {
        final a = input.indexWhere((e) => e['type'] == 'tool_execution_end' && e['toolCallId'] == id);
        final b = input.indexWhere((e) => e['type'] == 'message_end' && e['message']?['role'] == 'toolResult' && e['message']?['toolCallId'] == id);
        final temp = input[a]; input[a] = input[b]; input[b] = temp;
      }
    }
    for (final e in input) {
      reducer.handleEvent(e);
      if (mode == 'duplicate' && e['type'] == 'tool_execution_end') reducer.handleEvent(e);
    }
    final tools = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
    result[mode] = {
      'toolSeconds': reducer.usage.snapshot(rounds: 1, steps: 1, toolCalls: tools.length).toolSeconds,
      'cards': tools.map((b) => {'id': b.id, 'seconds': b.seconds, 'images': b.images.length}).toList(),
    };
  }
  print(jsonEncode(result));
  if (args.contains('--assert-idempotent')) {
    final normal = result['normal'] as Map;
    final duplicate = result['duplicate'] as Map;
    if (normal['toolSeconds'] != duplicate['toolSeconds']) {
      throw StateError('duplicate tool end changed aggregate duration');
    }
  }
}
