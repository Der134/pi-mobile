import 'dart:async';
import 'dart:io';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'lib/main.dart' as app;
import 'lib/engine_setup.dart';
import 'lib/engine_service.dart';
import 'lib/session_manager.dart';
import 'lib/workspace_manager.dart';
import 'lib/ui/primitives.dart';
import 'lib/ui/nav.dart';
import 'lib/ui/chat.dart' show PiComposer;
import 'process_adapter.dart' as adapter;
void main(){testWidgets('production UI callbacks: ${const String.fromEnvironment('CASE')}',(tester)async{
 final root=Directory.current.createTempSync('case-');EngineSetup.root=root.path.replaceAll('\\','/');
 final slashRoot=EngineSetup.root.substring(2);expect(Directory(slashRoot).resolveSymbolicLinksSync(),root.resolveSymbolicLinksSync());
 final a='$slashRoot/A',b='$slashRoot/B';Directory(a).createSync();Directory(b).createSync();
 Directory('${root.path}/pihome/sessions').createSync(recursive:true);
 for(final f in ['libnode.so','cli.js']){File('${root.path}/$f').writeAsStringSync('never executed');}
 final fa='${EngineSetup.root}/pihome/sessions/a.jsonl',fb='${EngineSetup.root}/pihome/sessions/b.jsonl';
 for(final e in [(fa,a,'UI-A'),(fb,b,'UI-B')]){File(e.$1).writeAsStringSync('${jsonEncode({'type':'session','id':e.$3,'cwd':e.$2})}\n${jsonEncode({'type':'message','message':{'role':'user','content':e.$3}})}\n');}
 SharedPreferences.setMockInitialValues({'workspace.current':a});
 final svc=EngineService.instance;svc.cwdOverride=a;
 final gate=Completer<void>();var hold=false,reached=false;
 final messenger=TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
 Future<Object?> channel(MethodCall c)async{
  print('CHANNEL ${c.method}');
  if(c.method=='nativeLibraryDir'){if(hold){reached=true;print('GATE cwd captured');await gate.future;}return EngineSetup.root;}
  return true;
 }
 messenger.setMockMethodCallHandler(const MethodChannel('pipocket/engine_fg'),channel);
 messenger.setMockMethodCallHandler(const MethodChannel('pipocket/native'),channel);
 messenger.setMockMethodCallHandler(const MethodChannel('pipocket/storage'),(c)async=>slashRoot);
 tester.view.physicalSize=const Size(1600,1400);tester.view.devicePixelRatio=1;
 svc.status.addListener(()=>print('STATUS virtual=${tester.binding.clock.now()} ${svc.status.value.name}'));
 Future<void> flush()async{await tester.runAsync(()async{await Future<void>.delayed(const Duration(milliseconds:60));});await tester.pump(const Duration(milliseconds:1));}
 Future<void> until(bool Function() f)async{for(var i=0;i<100&&!f();i++){await flush();}expect(f(),true);}
 Finder button(String label)=>find.byWidgetPredicate((w)=>w is PiGhostButton&&w.label==label).hitTestable();
 void state(String tag){print('BUTTONS $tag ${find.byType(PiGhostButton).evaluate().map((e){final w=e.widget as PiGhostButton;return '${w.label}:${w.onTap!=null}';}).join(' | ')}');}
 var holdStop=false;void Function()? releaseStop;
 Future<void> tap(Finder f)async{expect(f,findsOneWidget);await tester.runAsync(()=>runZoned(()=>tester.tap(f),zoneSpecification:ZoneSpecification(createTimer:(self,parent,zone,duration,callback){
  if(holdStop&&duration==const Duration(milliseconds:300)){
   final timer=parent.createTimer(zone,const Duration(days:1),callback);
   releaseStop=(){timer.cancel();zone.run(callback);};print('GATE stop 300ms continuation paused');return timer;
  }
  return parent.createTimer(zone,duration,callback);
 })));await tester.pump();}
 final which=const String.fromEnvironment('CASE');
 try{
  await tester.pumpWidget(const app.PiPocketApp());await until(()=>find.text('UI-A').hitTestable().evaluate().isNotEmpty);expect(tester.takeException(),isNull);
  if(which=='cross'){
   await tap(button('启动引擎'));await until(()=>svc.isRunning);await flush();
   await tap(find.descendant(of:find.byType(PiRail),matching:find.text('引擎')).hitTestable());state('engine ready');final old=adapter.Process.all.first;
   holdStop=true;await tap(button('停止引擎'));await until(()=>releaseStop!=null);holdStop=false;state('engine stopping');
   expect(tester.widget<PiGhostButton>(find.byWidgetPredicate((w)=>w is PiGhostButton&&w.label=='启动引擎').first).onTap,isNull);
   await tap(find.descendant(of:find.byType(PiRail),matching:find.text('聊天')).hitTestable());state('other pane while stop waiting');
   expect(tester.widget<PiGhostButton>(button('启动引擎')).onTap,isNotNull);
   await tap(button('启动引擎'));await until(()=>adapter.Process.all.length==2&&svc.isRunning);
   final current=adapter.Process.all.last;expect(adapter.Process.killed,isEmpty);print('BEFORE timer old=${old.pid} new=${current.pid}');
   await tester.runAsync(()async{releaseStop!();});await until(()=>!current.alive);await flush();
   print('FINAL cross oldAlive=${old.alive} newAlive=${current.alive} killed=${adapter.Process.killed} status=${svc.status.value.name}');
   expect(old.alive,true);expect(adapter.Process.killed,[current.pid]);expect(svc.status.value,EngineStatus.crashed);
  }else if(which=='sessions'){
   await tap(button('启动引擎'));await until(()=>svc.isRunning);await flush();
   final r=Completer<void>(),release=Completer<void>();IOOverrides.global=GateIO(fa,r,release);
   await tap(find.text('UI-A').hitTestable());await until(()=>r.isCompleted);
   final card=find.ancestor(of:find.text('UI-B').hitTestable(),matching:find.byType(InkWell)).first;
   print('BUTTON B enabled=${tester.widget<InkWell>(card).onTap!=null} while A suspended');expect(tester.widget<InkWell>(card).onTap,isNotNull);
   await tap(find.text('UI-B').hitTestable());await until(()=>SessionManager.instance.currentSessionFile?.replaceAll('\\','/')==fb&&svc.cwdOverride==b);
   release.complete();await until(()=>svc.cwdOverride==a);IOOverrides.global=null;
   final stored=await tester.runAsync(()=>WorkspaceManager.instance.currentPath());
   print('FINAL sessions session=${SessionManager.instance.currentSessionFile} stored=$stored override=${svc.cwdOverride}');
   expect(SessionManager.instance.currentSessionFile?.replaceAll('\\','/'),fb);expect(stored,a);expect(svc.cwdOverride,a);
  }else if(which=='workspace'){
   hold=true;await tap(button('启动引擎'));await until(()=>reached);state('starting');
   final input=find.descendant(of:find.byType(PiComposer),matching:find.byType(EditableText)).hitTestable();expect(input,findsOneWidget);
   await tester.enterText(input,'/cd $b');await tester.pump();print('INPUT cd while status=${svc.status.value.name}');
   await tester.testTextInput.receiveAction(TextInputAction.send);await tester.pump();await until(()=>svc.cwdOverride==b);
   print('BEFORE resume selected=$b');gate.complete();await until(()=>svc.isRunning);await flush();
   final p=adapter.Process.all.single;final stored=await tester.runAsync(()=>WorkspaceManager.instance.currentPath());
   print('FINAL workspace spawnCwd=${p.cwd} stored=$stored override=${svc.cwdOverride}');expect(p.cwd,a);expect(stored,b);expect(svc.cwdOverride,b);
  }else{throw StateError(which);}
  expect(tester.takeException(),isNull);print('ASSERT_CASE_OK $which');
 }finally{
  IOOverrides.global=null;
  await tester.runAsync(()async{await svc.stop();for(final p in adapter.Process.all){p.kill();await p.exitCode.timeout(const Duration(seconds:2),onTimeout:()=>-999);}});
  for(var i=0;i<8;i++){await flush();}
  await tester.pumpWidget(const SizedBox());
  root.deleteSync(recursive:true);print('CLEANUP done');
 }
});}
final class GateIO extends IOOverrides{
 GateIO(this.target,this.reached,this.release);final String target;final Completer<void> reached,release;bool armed=true;
 @override File createFile(String path){final f=super.createFile(path);return path.replaceAll('\\','/')==target&&armed?GateFile(f,this):f;}
}
class GateFile implements File{
 GateFile(this.file,this.gate);final File file;final GateIO gate;
 @override String get path=>file.path;
 @override bool existsSync()=>file.existsSync();
 @override Future<RandomAccessFile> open({FileMode mode=FileMode.read})=>file.open(mode:mode);
 @override Stream<List<int>> openRead([int? start,int? end])async*{if(gate.armed){gate.armed=false;gate.reached.complete();await gate.release.future;}yield* file.openRead(start,end);}
 @override dynamic noSuchMethod(Invocation i)=>throw UnsupportedError('${i.memberName}');
}
