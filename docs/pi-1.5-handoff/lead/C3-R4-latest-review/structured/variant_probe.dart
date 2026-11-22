import 'dart:convert';
import 'dart:io';
import 'app/lib/engine_log.dart';
import '../baseline/app/lib/engine_log.dart' as legacy;

// The exact helper body from the current diagnostic variant is inserted here.
__HELPER__

void main(List<String> args) {
  final results = <Map<String, dynamic>>[];
  void check(String name, bool Function() body) {
    try { results.add({'name':name,'ok':body()}); }
    catch (e) { results.add({'name':name,'ok':false,'errorType':'${e.runtimeType}'}); }
  }
  String delta(String value) {
    final decoded=jsonDecode(_c3RedactFrame(jsonEncode({'type':'message_update','assistantMessageEvent':{'type':'toolcall_delta','contentIndex':1,'delta':value}}))) as Map;
    return (decoded['assistantMessageEvent'] as Map)['delta'] as String;
  }
  final preserves = <String,String>{
    'normal compact original delta':'{"label":"A","mode":"success"}',
    'escaped quote path JSON':jsonEncode({'note':'say "hello"','path':r'C:\repo\file.txt'}),
    'valid JSON whitespace':'{ "label": "A" }',
    'escaped fragment':r'hello \"world\"',
    'whitespace fragment':' \t\r\n ',
    'escaped slash fragment':r'https:\/\/example.test\/path',
    'literal newline fragment':'first\nsecond',
  };
  for (final entry in preserves.entries) check('preserve ${entry.key}',()=>delta(entry.value)==entry.value);
  check('top-level credentials',(){final redacted=_c3RedactFrame(jsonEncode({'api_key':'fake-C3-secret','content':'Bearer testC3Bearer sk-abcdefghijklmnop'}));return !['fake-C3-secret','testC3Bearer','sk-abcdefghijklmnop'].any(redacted.contains);});
  check('JSON credential leaf retains safe member',(){final redacted=delta('{"api_key":"fake-C3-secret","safe":"z"}');final parsed=jsonDecode(redacted) as Map;return !redacted.contains('fake-C3-secret')&&parsed['safe']=='z';});
  check('fragment credential keeps delimiter',()=>delta('{"api_key":"fake-C3-secret",')=='{"api_key":"***",');
  check('Bearer leaf preserves following quote',(){final redacted=delta('{"note":"Bearer testC3Bearer","safe":"z"}');final parsed=jsonDecode(redacted) as Map;return !redacted.contains('testC3Bearer')&&parsed['safe']=='z';});
  check('escaped JSON credential leaf',(){final redacted=delta(r'{\"api_key\":\"fake-C3-secret\",\"safe\":\"z\"}');return !redacted.contains('fake-C3-secret')&&redacted.contains(r'\"safe\":\"z\"');});
  check('ordinary key remains conservative',()=>!delta('{"key":"node_modules/parser"}').contains('node_modules/parser'));
  check('JSON credential containing escapes',(){
    final source=jsonEncode({'api_key':'fake"quoted\\secret','safe':'unchanged'});
    final redacted=delta(source);
    final parsed=jsonDecode(redacted) as Map;
    return parsed['api_key']=='***'&&parsed['safe']=='unchanged';
  });
  check('escaped JSON credential containing escapes',(){
    final source=jsonEncode(jsonEncode({'api_key':'fake"quoted\\secret','safe':'unchanged'}));
    final redacted=delta(source.substring(1,source.length-1));
    final plain=jsonDecode('"$redacted"') as String;
    final parsed=jsonDecode(plain) as Map;
    return parsed['api_key']=='***'&&parsed['safe']=='unchanged';
  });
  check('escaped JSON Bearer keeps delimiter',(){
    final source=jsonEncode('{"note":"Bearer testC3Bearer","safe":"z"}');
    final redacted=delta(source.substring(1,source.length-1));
    final plain=jsonDecode('"$redacted"') as String;
    final parsed=jsonDecode(plain) as Map;
    return !plain.contains('testC3Bearer')&&parsed['safe']=='z';
  });
  final legacyInputs=[...preserves.values,'Bearer fake-value rest','{"api_key":"fake-C3-secret"}','sk-abcdefghijklmnop',r'https://example.test/path?api_key=fake#fragment'];
  for (var i=0;i<legacyInputs.length;i++) check('legacy redactLine unchanged $i',()=>EngineLog.redactLine(legacyInputs[i])==legacy.EngineLog.redactLine(legacyInputs[i]));
  final failures=results.where((r)=>r['ok']!=true).length;
  final report={'cases':results.length,'failures':failures,'results':results,'scope':'single complete frame leafs; no guarantee for credentials split across separate frames'};
  File(args.single).writeAsStringSync(jsonEncode(report));
  print(jsonEncode(report));
  exitCode=failures==0?0:1;
}
