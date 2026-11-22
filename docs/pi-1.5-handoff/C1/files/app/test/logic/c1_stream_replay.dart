import 'dart:convert';
import 'dart:io';
import '../../lib/chat_reducer.dart';

void require(bool value, String message) {
  if (!value) throw StateError(message);
}

void main(List<String> args) {
  final folder = Directory(args.single);
  var runs = 0;
  for (final file in folder.listSync().whereType<File>().where((f) => f.path.endsWith('.rpc.jsonl.gz'))) {
    final events = const LineSplitter().convert(utf8.decode(gzip.decode(file.readAsBytesSync())))
        .where((line) => line.isNotEmpty)
        .map((line) => jsonDecode(line) as Map<String, dynamic>).toList();
    for (final reversed in [false, true]) {
      final input = List<Map<String, dynamic>>.of(events);
      if (reversed) {
        final end = input.indexWhere((e) => e['type'] == 'tool_execution_end');
        final message = input.indexWhere((e) => e['type'] == 'message_end' && e['message']?['role'] == 'toolResult');
        if (end < 0 || message < 0) continue;
        final item = input[end]; input[end] = input[message]; input[message] = item;
      }
      final reducer = ChatReducer();
      for (final event in input) {
        if (event['type'] == 'tool_execution_update' && file.path.contains('abort-tool')) {
          reducer.markRunningToolsAborted();
        }
        reducer.handleEvent(event);
        if (event['type'] == 'tool_execution_update') {
          final tool = reducer.msgs.expand((m) => m.blocks).singleWhere((b) => b.id == event['toolCallId']);
          require(tool.output == reducer.contentText(event['partialResult']['content']), '${file.path}: partial update missing');
          require(tool.images.length == reducer.imageParts(event['partialResult']['content']).length, '${file.path}: partial image missing before end');
        }
      }
      final blocks = reducer.msgs.expand((m) => m.blocks).toList();
      final tools = blocks.where((b) => b.kind == 'tool').toList();
      if (!file.path.contains('interrupt') && !file.path.contains('abort-stream')) {
        require(tools.length == 1, '${file.path}: duplicate or missing tool ${tools.length}');
        require(!tools.single.partialToolResult, '${file.path}: partial state remains after end');
        require(!tools.single.runningTool, '${file.path}: running after settled');
        require(tools.single.seconds != null && tools.single.seconds!.isNotEmpty, '${file.path}: missing elapsed');
        if (file.path.contains('abort-tool')) {
          require(tools.single.aborted, '${file.path}: abort state lost');
          require(tools.single.output.contains('C1-PARTIAL 中文'), '${file.path}: partial tool text lost');
          final partial = input.where((e) => e['type'] == 'tool_execution_update')
              .expand((e) => (e['partialResult']['content'] as List)).where((c) => c['type'] == 'image').toList();
          if (partial.isNotEmpty) {
            require(tools.single.images.length == partial.length, '${file.path}: partial tool image lost or duplicated');
            require(tools.single.images.single.data == partial.single['data'], '${file.path}: partial image bytes changed');
          }
        }
      }
      require(blocks.any((b) => b.text.contains('C1 prefix')), '${file.path}: partial text lost');
      runs++;
      print('PASS ${file.uri.pathSegments.last} ${reversed ? "captured-terminal-pair-reversed" : "actual-order"}');
    }
  }
  print('replay cases=$runs');
}
