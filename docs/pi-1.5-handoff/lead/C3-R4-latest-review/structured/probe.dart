import 'dart:convert';
import 'dart:io';
import '../repo/app/lib/engine_log.dart';
  String _c3RedactFrame(String raw) {
    dynamic redact(dynamic value) {
      if (value is Map) {
        return value.map((key, item) {
          final field = key.toString().toLowerCase();
          const secrets = {'key', 'apikey', 'api_key', 'token', 'password',
            'client_secret', 'access_token', 'authorization'};
          return MapEntry(key, secrets.contains(field) ? '***' : redact(item));
        });
      }
      if (value is List) return value.map(redact).toList();
      return value is String ? EngineLog.redactLine(value) : value;
    }
    try { return jsonEncode(redact(jsonDecode(raw))); }
    on FormatException { return EngineLog.redactLine(raw); }
  }
void main(List<String> args) {
 final cases = <String,String>{
  'normal original tool delta': '{"label":"A","mode":"success"}',
  'escaped quote and path JSON': jsonEncode({'note':'say "hello"','path':r'C:\repo\file.txt'}),
  'valid JSON whitespace': '{ "label": "A" }',
  'escaped quote fragment': r'hello \"world\"',
  'ordinary key JSON': jsonEncode({'key':'node_modules/parser'}),
 };
 final result=<Object?>[];
 for(final e in cases.entries) {
  final frame={'type':'message_update','assistantMessageEvent':{'type':'toolcall_delta','contentIndex':1,'delta':e.value}};
  final redacted=_c3RedactFrame(jsonEncode(frame));
  final decoded=jsonDecode(redacted) as Map<String,dynamic>;
  final actual=(decoded['assistantMessageEvent'] as Map)['delta'] as String;
  bool parses(String s){try{jsonDecode(s);return true;}on FormatException{return false;}}
  result.add({'name':e.key,'unchanged':e.value==actual,'beforeLength':e.value.length,'afterLength':actual.length,'innerValidBefore':parses(e.value),'innerValidAfter':parses(actual),'outerValid':true});
 }
 final fakeFrame={'api_key':'fake-C3-secret','content':'Bearer testC3Bearer sk-abcdefghijklmnop'};
 final redacted=_c3RedactFrame(jsonEncode(fakeFrame));
 final absent=['fake-C3-secret','testC3Bearer','sk-abcdefghijklmnop'].every((x)=>!redacted.contains(x));
 File(args.single).writeAsStringSync(jsonEncode({'cases':result,'threeFakeSecretsAbsent':absent}));
 print(jsonEncode({'cases':result,'threeFakeSecretsAbsent':absent}));
}
