from pathlib import Path
import hashlib,json,re,subprocess

out=Path(__file__).resolve().parent
root=out.parents[4]
work=Path(r'C:/Users/12648/AppData/Local/Temp/pipocket-c3-large-lead-nlv58upu/structured-render')
work.mkdir()
patch=root/'docs/pi-1.5-handoff/C3-R4/trace-structured/trace-structured.patch'
text=patch.read_text(encoding='utf8')
start=text.index('+  String _c3RedactFrame(')
end=text.index('+\n+  // C3-R3 diagnostic build only.',start)
helper='\n'.join(line[1:] for line in text[start:end].splitlines())
assert helper.count('EngineLog.redactLine')==2
source='''import 'dart:convert';
import 'dart:io';
import '../repo/app/lib/engine_log.dart';
'''+helper+'''
void main(List<String> args) {
 final cases = <String,String>{
  'normal original tool delta': '{"label":"A","mode":"success"}',
  'escaped quote and path JSON': jsonEncode({'note':'say "hello"','path':r'C:\\repo\\file.txt'}),
  'valid JSON whitespace': '{ "label": "A" }',
  'escaped quote fragment': r'hello \\"world\\"',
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
'''
(work/'probe.dart').write_text(source,encoding='utf8')
(out/'probe.dart').write_text(source,encoding='utf8')
cmd=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run',str(work/'probe.dart'),str(out/'probe-result.json')]
r=subprocess.run(cmd,cwd=work,capture_output=True,timeout=60)
(out/'probe.stdout').write_bytes(r.stdout);(out/'probe.stderr').write_bytes(r.stderr)
(out/'COMMAND.json').write_text(json.dumps({'args':cmd,'exit':r.returncode,'helperSha256':hashlib.sha256(helper.encode()).hexdigest(),'patchSha256':hashlib.sha256(patch.read_bytes()).hexdigest(),'engineLogSha256':hashlib.sha256((work.parent/'repo/app/lib/engine_log.dart').read_bytes()).hexdigest(),'method':'exact added _c3RedactFrame helper extracted from published patch; real frozen EngineLog import'},indent=2),encoding='utf8')
print(r.returncode,r.stdout.decode('utf8'),r.stderr.decode('utf8'))
