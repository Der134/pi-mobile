import 'dart:convert';
import 'dart:io';
import 'lib/chat_reducer.dart';
void main(List<String> args) {
  final reducer = ChatReducer();
  for (final line in File(args.single).readAsLinesSync()) {
    final row = jsonDecode(line) as Map<String, dynamic>;
    if (row['phase'] != 'line' || row['raw'] is! String) continue;
    final event = jsonDecode(row['raw'] as String) as Map<String, dynamic>;
    if (event['type'] == 'response') continue;
    reducer.handleEvent(event);
    if (event['type'] == 'tool_execution_end') {
      final before = reducer.liveStats.toolSeconds;
      reducer.handleEvent(event);
      final after = reducer.liveStats.toolSeconds;
      print(jsonEncode({'id':event['toolCallId'],'durationMs':event['durationMs'],'before':before,'after':after}));
      if (before != after) throw StateError('duplicate terminal counted time twice');
      return;
    }
  }
  throw StateError('no terminal event');
}
