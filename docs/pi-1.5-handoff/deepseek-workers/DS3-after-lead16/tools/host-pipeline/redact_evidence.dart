import 'dart:convert';
import 'dart:io';
import 'package:pipocket/engine_log.dart';

String rep(String s, int n) => List<String>.filled(n, s).join();

void main(List<String> args) {
  final mode = args[0];
  final input = File(args[1]).readAsStringSync();
  final output = args[2];
  if (mode == 'lines') {
    final lines = const LineSplitter().convert(input);
    final out = StringBuffer();
    for (final line in lines) {
      out.writeln(EngineLog.redactLine(line));
    }
    File(output).writeAsStringSync(out.toString());
  } else {
    File(output).writeAsStringSync(EngineLog.redactLine(input));
  }
  final samples = <String, String>{
    'sk': 'sk-' + rep('A', 4) + rep('B', 16),
    'bearer': 'Bearer ' + rep('C', 24),
    'json': '{"apiKey":"' + rep('D', 24) + '","note":"ok"}',
  };
  final failures = <String>[];
  for (final entry in samples.entries) {
    final redacted = EngineLog.redactLine(entry.value);
    final needle = entry.key == 'sk' ? rep('B', 16) : (entry.key == 'bearer' ? rep('C', 24) : rep('D', 24));
    if (redacted.contains(needle)) failures.add(entry.key);
  }
  if (failures.isNotEmpty) {
    stderr.writeln('SELFTEST_FAIL ' + failures.join(','));
    exitCode = 1;
    return;
  }
  print(jsonEncode({'ok': true, 'mode': mode, 'selfTest': samples.keys.toList()}));
}
