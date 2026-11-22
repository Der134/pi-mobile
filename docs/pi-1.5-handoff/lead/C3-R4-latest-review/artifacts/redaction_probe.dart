import 'dart:convert';
import 'dart:io';
import 'engine_log.dart';

void main(List<String> args) {
  final results = <Map<String, Object>>[];
  void check(String name, String raw, List<String> forbidden) {
    final outer = jsonEncode({'phase': 'send', 'raw': EngineLog.redactLine(raw)});
    if (forbidden.any(outer.contains)) throw StateError('$name did not redact');
    final decoded = jsonDecode(outer) as Map<String, dynamic>;
    if (decoded['phase'] != 'send' || decoded['raw'] is! String) throw StateError('trace row damaged');
    results.add({'name': name, 'redacted': true});
  }
  const token = 'sk-TESTabcdefghijklmnopqrstuv';
  const bearer = 'credentialBearerSynthetic123';
  const jsonSecret = 'credentialJsonSynthetic123';
  check('token family in text', 'provider says $token', [token]);
  check('Bearer in text', 'Authorization: Bearer $bearer', [bearer]);
  for (final key in ['key', 'apiKey', 'api_key', 'token', 'password', 'APIKEY']) {
    check('JSON credential field $key', jsonEncode({key: jsonSecret, 'preserve': 'ordinary text'}), [jsonSecret]);
  }
  check('JSON nested list credentials', jsonEncode({'frames': [{'apiKey': jsonSecret, 'text': 'Bearer $bearer $token'}]}), [jsonSecret, bearer, token]);
  check('JSON quoted credential document', jsonEncode({'message': jsonEncode({'api_key': jsonSecret})}), [jsonSecret]);
  check('escaped JSON credential document', jsonEncode({'api_key': jsonSecret}).replaceAll('"', r'\"'), [jsonSecret]);
  final normal = jsonEncode({'type': 'tool_execution_end', 'result': {'content': [{'type': 'text', 'text': 'ordinary text'}, {'type': 'image', 'data': 'YWJj', 'mimeType': 'image/png'}]}});
  if (jsonDecode(EngineLog.redactLine(normal)).toString() != jsonDecode(normal).toString()) throw StateError('normal content damaged');
  results.add({'name': 'ordinary text/image payload preserved', 'redacted': true});
  File(args.single).writeAsStringSync(jsonEncode({'cases': results, 'count': results.length, 'pass': true, 'scope': 'frozen EngineLog before outer trace JSON encoding; synthetic credentials only'}));
  stdout.writeln(jsonEncode({'cases': results.length, 'pass': true}));
}
