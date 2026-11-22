import 'dart:convert';
import 'dart:io';
import 'lib/chat_reducer.dart';

void main(List<String> args) {
  final frames = File(args.single).readAsLinesSync().map((s) => jsonDecode(s) as Map)
      .where((r) => r['phase'] == 'line')
      .map((r) => jsonDecode(r['raw']) as Map<String,dynamic>).toList();
  final end = frames.firstWhere((e) => e['type'] == 'tool_execution_end');
  double seconds(ChatReducer r) => r.liveStats.toolSeconds ?? 0;
  final results = <String,dynamic>{};
  final orphan = ChatReducer();
  orphan.handleEvent(end);
  final once = seconds(orphan);
  orphan.handleEvent(end);
  results['no-start'] = {'once': once, 'duplicate': seconds(orphan), 'cards': orphan.msgs.expand((m)=>m.blocks).where((b)=>b.kind=='tool').length};
  final reuse = ChatReducer();
  for(final e in frames) { reuse.handleEvent(e); }
  final previous = seconds(reuse);
  for(final e in frames) { reuse.handleEvent(e); }
  results['new-round-same-ids'] = {'first':previous,'total':seconds(reuse)};
  final clean = ChatReducer();
  for(final e in frames) { clean.handleEvent(e); }
  clean.reset();
  clean.handleEvent(end);
  results['reset'] = {'once':seconds(clean)};
  final late = ChatReducer();
  for(final e in frames) { late.handleEvent(e); }
  final prior = seconds(late);
  final firstEnd = frames.indexOf(end);
  for(final e in frames.take(firstEnd)) { late.handleEvent(e); }
  late.handleEvent(end); // byte-identical prior-round late frame before this run's own end
  final afterLate = seconds(late);
  for(final e in frames.skip(firstEnd)) { late.handleEvent(e); }
  results['late-prior-id-reuse'] = {'before':prior,'afterOldFrame':afterLate,'final':seconds(late)};
  print(jsonEncode(results));
}
