import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/chat_reducer.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/session_manager.dart';
import '__APP_URI__/test/runtime/engine_lifecycle_test.dart' show Native;
import '__APP_URI__/test/runtime/session_runtime_test.dart' show Workspaces;

class ProbeStartup extends EngineStartupIo {
  ProbeStartup(this.root, this.cli);
  final Directory root;
  final String cli;
  @override Future<Directory> supportDir() async => root;
  @override Future<File> piCli() async => File(cli);
  @override Future<File> npmCli() async => File('${root.path}/absent-npm.js');
  @override Future<void> ensureLibs() async {}
  @override Future<void> extractNpm() async {}
}

class WireCounters {
  int bytes=0, chunks=0, frames=0, currentLine=0, maxLine=0;
  void add(List<int> chunk) {
    bytes+=chunk.length; chunks++;
    for(final byte in chunk) {
      if(byte==10) {frames++;if(currentLine>maxLine)maxLine=currentLine;currentLine=0;}
      else {currentLine++;}
    }
  }
}

class ObservedProcess implements Process {
  ObservedProcess(this.inner,this.wire);
  final Process inner;
  final WireCounters wire;
  @override IOSink get stdin=>inner.stdin;
  @override Stream<List<int>> get stdout=>inner.stdout.map((chunk){wire.add(chunk);return chunk;});
  @override Stream<List<int>> get stderr=>inner.stderr;
  @override Future<int> get exitCode=>inner.exitCode;
  @override int get pid=>inner.pid;
  @override bool kill([ProcessSignal signal=ProcessSignal.sigterm])=>inner.kill(signal);
}

class ProbeLauncher extends EngineProcessLauncher {
  ProbeLauncher(this.config,this.wire);
  final Map<String,dynamic> config;
  final WireCounters wire;
  @override Future<Process> start(String executable,List<String> arguments,
      {required String workingDirectory,required Map<String,String> environment}) async {
    final clean={...environment};
    clean.removeWhere((key,_)=>['API_KEY','TOKEN','SECRET','CREDENTIAL'].any((word)=>key.toUpperCase().contains(word)));
    clean['C1_MULTI_IMAGE']=config['image'] as String;
    clean['PI_SKIP_VERSION_CHECK']='1';
    final process=await Process.start(config['node'] as String,[...arguments,
      '--no-session','--no-extensions','--no-skills','--no-prompt-templates',
      '-e',config['extension'] as String,'--provider','probe-c1-r2','--model','c1-r2','--thinking','off'],
      workingDirectory:workingDirectory,environment:clean,includeParentEnvironment:false);
    return ObservedProcess(process,wire);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('real Node large RPC reaches SessionManager and ChatReducer',() async {
    final config=jsonDecode(File(Platform.environment['C3_PIPELINE_CONFIG']!).readAsStringSync()) as Map<String,dynamic>;
    final support=Directory(config['support'] as String)..createSync(recursive:true);
    final workspace=Directory(config['workspace'] as String)..createSync(recursive:true);
    File('${support.path}/libnode.so').writeAsStringSync('test native boundary; launcher uses actual Node');
    final wire=WireCounters();
    final engine=EngineService(launcher:ProbeLauncher(config,wire),startupIo:ProbeStartup(support,config['cli'] as String),platform:Native(support));
    engine.cwdOverride=workspace.path;
    final sessions=SessionManager(service:engine,workspace:Workspaces(support));
    final reducer=ChatReducer();
    final consumer=sessions.attachConsumer();
    final settled=Completer<void>();
    final eventCounts=<String,int>{};
    final terminalTextStats=<Map<String,dynamic>>[];
    final authoritativeToolOutputs=<String,String>{};
    var reduceMicros=0,maxReduceMicros=0;
    final errors=<String>[];
    final started=Stopwatch()..start();
    final subscription=engine.events.listen((event){
      final type='${event['type']}';
      eventCounts[type]=(eventCounts[type]??0)+1;
      final message=event['message'];
      if(type=='tool_execution_end'||(type=='message_end'&&message is Map&&message['role']=='toolResult')) {
        final result=type=='tool_execution_end'?event['result']:message;
        final content=result is Map?result['content']:null;
        final texts=content is List?content.whereType<Map>().where((block)=>block['type']=='text').map((block)=>'${block['text']??''}').toList():<String>[];
        final combined=texts.join();
        final id=event['toolCallId']??(message is Map?message['toolCallId']:null);
        if(type=='tool_execution_end'&&id is String)authoritativeToolOutputs[id]=combined;
        terminalTextStats.add({'type':type,'toolCallId':id,'textBlockLengths':texts.map((text)=>text.length).toList(),'combinedCharacters':combined.length,'finalMarkers':[for(final label in ['A','B','C'])if(combined.contains('FINAL-$label'))label],'partialMarker':combined.contains('partial-'),'imageNotePrefixMatched':texts.length==2&&texts.last.startsWith('[Image: original ')});
      }
      final timing=Stopwatch()..start();
      try {
        sessions.consumeRunEvent(event,consumer,()=>reducer.handleEvent(event));
        if(type=='agent_settled'&&!settled.isCompleted)settled.complete();
      } catch(error) {
        errors.add(error.runtimeType.toString());
        if(!settled.isCompleted)settled.completeError(StateError('pipeline consumer failed'));
      } finally {
        timing.stop();reduceMicros+=timing.elapsedMicroseconds;
        if(timing.elapsedMicroseconds>maxReduceMicros)maxReduceMicros=timing.elapsedMicroseconds;
      }
    });
    var promptSuccess=false,settledReached=false;
    Map<String,dynamic>? report;
    try {
      await engine.start();
      final ready=await engine.rpc({'type':'get_state'},timeout:const Duration(seconds:60));
      if(ready['success']!=true)throw StateError('actual CLI did not answer get_state');
      final promptStarted=Stopwatch()..start();
      final reply=await sessions.runPrompt({'type':'prompt','message':'C1R2 large'},timeout:const Duration(seconds:60));
      promptSuccess=reply['success']==true;
      await settled.future.timeout(const Duration(seconds:60));
      settledReached=true;promptStarted.stop();
      await Future<void>.delayed(const Duration(milliseconds:30));
      final cards=reducer.msgs.expand((message)=>message.blocks).where((block)=>block.kind=='tool').toList();
      final finalText=reducer.msgs.expand((message)=>message.blocks).any((block)=>block.kind=='text'&&block.text.contains('C1 final large'));
      report={'scope':'real local Node process owned by EngineService; real JSONL -> SessionManager consumer -> ChatReducer; no widget/layout/device claims',
        'promptSuccess':promptSuccess,'settledReached':settledReached,'finalAssistantObserved':finalText,
        'elapsedMilliseconds':promptStarted.elapsedMilliseconds,'eventCounts':eventCounts,
        'wire':{'bytes':wire.bytes,'chunks':wire.chunks,'frames':wire.frames,'maxLineBytes':wire.maxLine},
        'reduceMicros':reduceMicros,'maxReduceMicros':maxReduceMicros,'consumerErrors':errors,'terminalTextStats':terminalTextStats,
        'runBarrier':engine.hasRunBarrier,'runUnknown':engine.runUnknown,'cards':cards.map((card)=>{'id':card.id,'running':card.runningTool,'error':card.isError,'aborted':card.aborted,'argumentCharacters':card.args.length,'imageCount':card.images.length,'outputCharacters':card.output.length,'rawFixtureTextOnlyMatched':card.output=='FINAL-${card.id.substring(card.id.length-1)}','authoritativeToolOutputMatched':card.output==authoritativeToolOutputs[card.id],'finalMarkerPresent':card.output.contains('FINAL-${card.id.substring(card.id.length-1)}'),'otherFinalMarkersPresent':['A','B','C'].where((label)=>label!=card.id.substring(card.id.length-1)).any((label)=>card.output.contains('FINAL-$label')),'partialMarkerPresent':card.output.contains('partial-')}).toList(),
        'totalElapsedMilliseconds':started.elapsedMilliseconds,'rawFramesArchived':false};
      File(config['result'] as String).writeAsStringSync(jsonEncode(report));
      expect(promptSuccess,isTrue);
      expect(eventCounts['tool_execution_end'],3);
      expect(eventCounts['agent_settled'],1);
      expect(cards.length,3);
      expect(cards.every((card)=>!card.runningTool&&!card.isError&&!card.aborted&&card.images.length==1),isTrue);
      expect(authoritativeToolOutputs.length,3);
      expect(cards.every((card)=>card.output==authoritativeToolOutputs[card.id]),isTrue);
      expect(cards.every((card)=>card.output.contains('FINAL-${card.id.substring(card.id.length-1)}')&&!card.output.contains('partial-')),isTrue);
      expect(cards.every((card)=>['A','B','C'].where((label)=>label!=card.id.substring(card.id.length-1)).every((label)=>!card.output.contains('FINAL-$label'))),isTrue);
      expect(terminalTextStats.every((row)=>row['imageNotePrefixMatched']==true),isTrue);
      expect(cards.any((card)=>card.args.length>=512000),isTrue);
      expect(finalText,isTrue);
      expect(engine.hasRunBarrier,isFalse);
      expect(engine.runUnknown,isFalse);
      expect(errors,isEmpty);
    } finally {
      if(report==null)File(config['result'] as String).writeAsStringSync(jsonEncode({'scope':'real local pipeline, incomplete','promptSuccess':promptSuccess,'settledReached':settledReached,'eventCounts':eventCounts,'wireBytes':wire.bytes,'wireFrames':wire.frames,'consumerErrors':errors,'rawFramesArchived':false}));
      await subscription.cancel();
      sessions.detachConsumer(consumer);
      await engine.stop();
    }
  },timeout:const Timeout(Duration(minutes:3)));
}
