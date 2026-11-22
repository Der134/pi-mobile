import 'dart:async';
import 'dart:convert';
import 'dart:io';

// Local JSONL transport fixture. It never contacts a model or network.
void main() {
  final pending = <Map<String, dynamic>>[];
  final allow = File('readiness-allow');
  final observed = File('readiness-requests.jsonl');
  void flush() {
    if (!allow.existsSync()) return;
    for (final cmd in pending) {
      stdout.writeln(jsonEncode({'type': 'response', 'id': cmd['id'],
        'command': 'get_state', 'success': true, 'data': <String, dynamic>{}}));
    }
    pending.clear();
  }
  Timer.periodic(const Duration(milliseconds: 20), (_) => flush());
  stdin.transform(utf8.decoder).transform(const LineSplitter()).listen((line) {
    final cmd = jsonDecode(line) as Map<String, dynamic>;
    if (cmd['type'] == 'prompt') throw StateError('MODEL CALL FORBIDDEN');
    if (cmd['id'] == null) return;
    if (cmd['type'] == 'get_state') {
      observed.writeAsStringSync('${jsonEncode({'type': 'get_state', 'id': cmd['id']})}\n', mode: FileMode.append);
      pending.add(cmd);
      flush();
    } else {
      stdout.writeln(jsonEncode({'type': 'response', 'id': cmd['id'],
        'command': cmd['type'], 'success': true, 'data': {'commands': <dynamic>[]}}));
    }
  });
}
