import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'engine_lifecycle_test.dart' show Fixture, tick;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('actual EngineService trace preserves leaves and masks synthetic secrets', () async {
    final fixture=Fixture();
    final published=<String,Map<String,dynamic>>{};
    final seen=Completer<void>();
    final subscription=fixture.service.events.listen((event){
      final name=event['probeCase'];
      if(name is String){published[name]=event;if(published.length==2&&!seen.isCompleted)seen.complete();}
    });
    final delta=' \t'+r'{ "path": "C:\\work\\folder\\note.txt", "quoted": "say \"hi\"", "spaced": " two  spaces " }'+'\n  ';
    final pathText=r'  C:\work\folder\"quoted name"\note.txt  ';
    const token='sk-ENTRYabcdefghijklmnopqrstuv';
    const bearer='entryBearerSynthetic12345';
    const key='entryJsonSynthetic12345';
    final input=<String,Map<String,dynamic>>{
      'normal':{'type':'message_update','probeCase':'normal','assistantMessageEvent':{'type':'toolcall_delta','contentIndex':0,'delta':delta},'pathText':pathText},
      'secrets':{'type':'message_update','probeCase':'secrets','assistantMessageEvent':{'type':'toolcall_delta','contentIndex':0,'delta':'Bearer $bearer token $token'},'api_key':key},
    };
    try {
      await fixture.service.start();
      final process=fixture.launcher.processes.single;
      for(final frame in input.values){process.emit(frame);}
      await seen.future.timeout(const Duration(seconds:3));
      await tick();
      await fixture.service.stop();
      final trace=File('${fixture.root.path}/probe-c3-r3-rpc.jsonl');
      final text=trace.readAsStringSync();
      final outer=text.split('\n').where((line)=>line.isNotEmpty).map((line)=>jsonDecode(line) as Map<String,dynamic>).toList();
      final inner=<String,Map<String,dynamic>>{};
      var innerCount=0,invalidInner=0;
      for(final row in outer){
        if(row['raw'] is! String)continue;
        try {
          final parsed=jsonDecode(row['raw'] as String);
          innerCount++;
          if(row['phase']=='line'&&parsed is Map<String,dynamic>&&parsed['probeCase'] is String)inner[parsed['probeCase'] as String]=parsed;
        } on FormatException {invalidInner++;}
      }
      final normal=inner['normal'];
      final event=normal?['assistantMessageEvent'];
      final decodedDelta=event is Map?event['delta']:null;
      final publishedEvent=published['normal']?['assistantMessageEvent'];
      final publishedDelta=publishedEvent is Map?publishedEvent['delta']:null;
      final report={
        'scope':'real EngineService private _onLine and _c3Trace invoked through LocalProcess.emit; synthetic fixtures only; no APK/device claim',
        'variant':Platform.environment['ENTRY_VARIANT'],
        'actualTraceFileCreated':trace.existsSync(),'traceRows':outer.length,'innerRawParsed':innerCount,'invalidInnerRaw':invalidInner,
        'normalCaseFound':normal!=null,'diagnosticDeltaPreserved':decodedDelta==delta,'diagnosticPathPreserved':normal?['pathText']==pathText,
        'leadingWhitespacePreserved':decodedDelta is String&&decodedDelta.startsWith(' \t'),
        'trailingWhitespacePreserved':decodedDelta is String&&decodedDelta.endsWith('\n  '),
        'publishedDeltaPreserved':publishedDelta==delta,'publishedPathPreserved':published['normal']?['pathText']==pathText,
        'syntheticTokenMasked':!text.contains(token),'syntheticBearerMasked':!text.contains(bearer),'syntheticJsonKeyMasked':!text.contains(key),
        'structuredCredentialFieldMasked':inner['secrets']?['api_key']=='***','modelCommands':process.commands.where((command)=>command['type']=='prompt').length,
        'fixtureSupportRoot':fixture.root.path,
      };
      File(Platform.environment['ENTRY_RESULT']!).writeAsStringSync(jsonEncode(report));
      File(Platform.environment['ENTRY_TRACE_COPY']!).writeAsBytesSync(trace.readAsBytesSync());
      expect(invalidInner,0);
      expect(inner.length,2);
      expect(publishedDelta==delta,isTrue);
      expect(published['normal']?['pathText']==pathText,isTrue);
      expect(decodedDelta==delta,isTrue);
      expect(normal?['pathText']==pathText,isTrue);
      expect(!text.contains(token)&&!text.contains(bearer)&&!text.contains(key),isTrue);
      expect(inner['secrets']?['api_key']=='***',isTrue);
      expect(process.commands.where((command)=>command['type']=='prompt'),isEmpty);
    } finally {
      await subscription.cancel();
      await fixture.dispose();
    }
  });
}
