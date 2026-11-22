import 'dart:convert';
import 'dart:io';
import 'lib/chat_reducer.dart';

void main(List<String> args) {
  final result = <String, dynamic>{};
  for (final mode in ['success', 'error', 'abort']) {
    final reducer = ChatReducer();
    final steps = <Map<String, dynamic>>[];
    final file = File('${args.first}/phone-c1-trace-$mode/engine-rpc-trace.jsonl');
    for (final line in file.readAsLinesSync()) {
      final row = jsonDecode(line) as Map<String, dynamic>;
      // Optional counterfactual control; the shipped chat page does not call this.
      if (args.contains('--mark-on-abort') && row['phase'] == 'send' &&
          jsonDecode(row['raw'])['type'] == 'abort') {
        reducer.markRunningToolsAborted();
      }
      if (row['phase'] != 'line') continue;
      final e = jsonDecode(row['raw']) as Map<String, dynamic>;
      reducer.handleEvent(e);
      final tools = reducer.msgs.expand((m) => m.blocks).where((b) => b.kind == 'tool').toList();
      steps.add({
        'event': e['type'], 'role': e['message']?['role'],
        'toolIds': tools.map((b) => b.id).toList(),
        'tools': tools.map((b) => {
          'id': b.id, 'output': b.output, 'images': b.images.length,
          'aborted': b.aborted, 'running': b.runningTool,
        }).toList(),
      });
    }
    result[mode] = steps;
  }
  print(jsonEncode(result));
  if (args.contains('--assert-three')) {
    for (final mode in ['success', 'error', 'abort']) {
      final steps = result[mode] as List<Map<String, dynamic>>;
      if ((steps.last['toolIds'] as List).length != 3) {
        throw StateError('$mode: expected three tool cards after the actual device trace');
      }
    }
  }
}
