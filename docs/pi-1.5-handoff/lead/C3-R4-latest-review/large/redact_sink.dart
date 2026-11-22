import 'dart:convert';
import 'dart:io';
import 'file:///F:/workspace/pi-mobile/pipocket/app/lib/engine_log.dart';

dynamic redact(dynamic value) {
  if (value is Map) {
    return value.map((key, item) => MapEntry(key,
      item is String && {'key', 'apikey', 'api_key', 'token', 'password'}.contains('$key'.toLowerCase())
        ? '***' : redact(item)));
  }
  if (value is List) return value.map(redact).toList();
  return value is String ? EngineLog.redactLine(value) : value;
}

Future<void> main(List<String> args) async {
  const prefixSecret = 'sk-localtestsecret0123456789';
  const bearerSecret = 'bearerLocalSecret0123456789';
  const fieldSecret = 'fieldLocalSecret0123456789';
  final sample = {'text': '$prefixSecret Bearer $bearerSecret', 'nested': {'apiKey': fieldSecret}};
  final safe = jsonEncode(redact(sample));
  if (safe.contains(prefixSecret) || safe.contains(bearerSecret) || safe.contains(fieldSecret)) {
    throw StateError('Redaction precondition failed');
  }
  final target = File(args.single);
  if (target.existsSync()) throw StateError('Fresh output path required');
  final sink = target.openWrite();
  var lines = 0;
  await for (final line in stdin.transform(utf8.decoder).transform(const LineSplitter())) {
    sink.writeln(jsonEncode(redact(jsonDecode(line))));
    lines++;
  }
  await sink.close();
  stdout.writeln(jsonEncode({'redactionTests': 3, 'lines': lines, 'bytes': target.lengthSync()}));
}
