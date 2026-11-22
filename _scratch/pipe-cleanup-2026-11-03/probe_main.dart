import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_setup.dart';
import 'package:pipocket/session_manager.dart';
import 'package:pipocket/workspace_manager.dart';

late Directory root;
final watch = Stopwatch()..start();
final lines = ValueNotifier<List<String>>([]);
void record(String event, [Map<String, Object?> data = const {}]) {
  final row = {'ms': watch.elapsedMilliseconds, 'event': event, ...data};
  File('${root.path}/device-audit.jsonl').writeAsStringSync('${jsonEncode(row)}\n', mode: FileMode.append, flush: true);
  lines.value = [...lines.value, jsonEncode(row)];
}
void check(bool ok, String label) {
  record('assert', {'label': label, 'ok': ok});
  if (!ok) throw StateError(label);
}
Future<Object?> outcome(Future<dynamic> work) async {
  try { await work; return null; } catch (e) { return e.toString(); }
}
Future<void> until(bool Function() predicate, String label) async {
  final limit = DateTime.now().add(const Duration(seconds: 8));
  while (!predicate()) {
    if (DateTime.now().isAfter(limit)) throw StateError('timeout: $label');
    await Future<void>.delayed(const Duration(milliseconds: 20));
  }
}
void release(Completer<void>? gate) { if (gate != null && !gate.isCompleted) gate.complete(); }
List<Map<String,dynamic>> childRows() {
  final f = File('${root.path}/child-trace.jsonl');
  if (!f.existsSync()) return [];
  return f.readAsLinesSync().where((s) => s.isNotEmpty).map((s) => jsonDecode(s) as Map<String,dynamic>).toList();
}

class Startup extends EngineStartupIo {
  Completer<void>? libsGate;
  final libsEntered = Completer<void>();
  @override Future<File> piCli() async => File('${root.path}/fixed_engine.cjs');
  @override Future<File> npmCli() async => File('${root.path}/no-npm.cjs');
  @override Future<void> extractNpm() async {}
  @override Future<void> ensureLibs() async {
    if (!libsEntered.isCompleted) libsEntered.complete();
    if (libsGate != null) await libsGate!.future;
    await super.ensureLibs();
  }
}
class Launcher extends EngineProcessLauncher {
  final processes = <Process>[];
  final exits = <int,int>{};
  final cwds = <String>[];
  @override Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String,String> environment}) async {
    final p = await super.start(executable, arguments, workingDirectory: workingDirectory, environment: environment);
    processes.add(p); cwds.add(workingDirectory);
    record('process-start', {'pid':p.pid,'cwd':workingDirectory});
    p.exitCode.then((code) { exits[p.pid] = code; record('process-exit', {'pid':p.pid,'code':code}); });
    return p;
  }
}
class Native extends EnginePlatform {
  Completer<void>? stopGate;
  final stopEntered = Completer<void>();
  @override Future<void> startForeground() async {
    record('fgs-start-call'); await super.startForeground(); record('fgs-start-return');
  }
  @override Future<void> stopForeground() async {
    record('fgs-stop-call');
    if (!stopEntered.isCompleted) stopEntered.complete();
    if (stopGate != null) await stopGate!.future;
    await super.stopForeground(); record('fgs-stop-return');
  }
}
class Workspaces extends WorkspaceManager {
  Completer<void>? saveGate;
  final saveEntered = Completer<void>();
  @override Future<void> setCurrentPath(String path) async {
    record('save-enter', {'path':path});
    if (!saveEntered.isCompleted) saveEntered.complete();
    if (saveGate != null) await saveGate!.future;
    await super.setCurrentPath(path);
    record('save-done', {'path':path});
  }
}
class RetryMarker extends EngineActiveMarker {
  bool failRemoval=false;
  @override Future<void> set(String path,bool active) async {
    if(!active && failRemoval) { failRemoval=false; throw const FileSystemException('controlled marker removal failure'); }
    await super.set(path,active);
  }
}
class CaseContext {
  final startup = Startup();
  final launcher = Launcher();
  final native = Native();
  final ws = Workspaces();
  final marker = RetryMarker();
  late final EngineService engine = EngineService(startupIo: startup, launcher: launcher, platform: native, marker: marker);
  late final SessionManager sessions = SessionManager(service:engine, workspace:ws);
  late String a,b,sa,sb;
  Future<void> init(String name) async {
    for (final flag in ['hold-switch','hold-name','reject-switch']) {
      final f = File('${root.path}/$flag'); if (f.existsSync()) f.deleteSync();
    }
    a = '${root.path}/cases/$name/A'; b = '${root.path}/cases/$name/B';
    Directory(a).createSync(recursive:true); Directory(b).createSync(recursive:true);
    await WorkspaceManager().setCurrentPath(a);
    sa = await ws.seedSession(a); sb = await ws.seedSession(b);
    engine.cwdOverride = a;
    engine.status.addListener(() => record('status', {'value':engine.status.value.name,
      'canStart':engine.canStart,'isBusy':engine.isBusy,'generation':engine.currentLaunchSpec?.generationId}));
    sessions.sessionChanged.addListener(() => record('session', {'file':sessions.currentSessionFile,
      'effective':sessions.effectiveWorkspace,'pending':sessions.pendingWorkspace}));
  }
  void hold(String flag) => File('${root.path}/$flag').writeAsStringSync('hold');
  void unhold(String flag) { final f=File('${root.path}/$flag'); if(f.existsSync()) f.deleteSync(); }
  Future<void> start() async {
    await engine.start(); check(engine.isRunning, 'running');
    check(engine.foregroundError.value == null, 'FGS accepted');
    check(engine.markerError.value == null, 'marker saved');
    await until(() => childRows().any((r) => r['pid']==launcher.processes.last.pid && r['type']=='spawn'), 'child ready');
  }
  Future<void> cleanup() async {
    release(startup.libsGate); release(ws.saveGate); release(native.stopGate);
    for(final f in ['hold-switch','hold-name','reject-switch']) { unhold(f); }
    await engine.stop();
    await until(() => launcher.exits.length == launcher.processes.length,'all child exits');
    check(engine.status.value == EngineStatus.stopped,'cleanup stopped');
    check(!File('${root.path}/engine_active').existsSync(),'marker removed');
  }
}

Future<void> serial(CaseContext c) async {
  await c.start(); c.hold('hold-switch');
  final pid=c.launcher.processes.single.pid;
  final one=c.sessions.switchSession(c.sa);
  await until(()=>childRows().any((r)=>r['pid']==pid && r['type']=='switch_session'),'first switch');
  final two=c.sessions.switchSession(c.sb);
  await Future<void>.delayed(const Duration(milliseconds:150));
  check(childRows().where((r)=>r['pid']==pid && r['type']=='switch_session').length==1,'B queued behind A');
  c.unhold('hold-switch'); await one; await two;
  check(c.sessions.currentSessionFile==c.sb,'session B');
  check(await c.ws.currentPath()==c.b && c.engine.cwdOverride==c.b && c.sessions.effectiveWorkspace==c.b,'all paths B');
  final st=await c.engine.rpc({'type':'get_state'});
  check(st['data']['cwd']==c.b,'child runtime B');
}
Future<void> startWorkspace(CaseContext c) async {
  c.startup.libsGate=Completer<void>();
  final start=c.engine.start(); await c.startup.libsEntered.future;
  final enter=c.sessions.enterWorkspace(c.b);
  await Future<void>.delayed(const Duration(milliseconds:150));
  check(await c.ws.currentPath()==c.a,'desired A while starting');
  check(c.engine.isBusy && !c.engine.canStart,'start button disabled while starting');
  release(c.startup.libsGate); await start; check((await enter).ok,'workspace entered');
  check(c.launcher.cwds.single==c.a,'immutable spawn A');
  check(c.sessions.effectiveWorkspace==c.b && await c.ws.currentPath()==c.b,'runtime and desired B');
  final st=await c.engine.rpc({'type':'get_state'}); check(st['data']['cwd']==c.b,'child runtime B');
}
Future<void> restartSave(CaseContext c) async {
  await c.start(); c.ws.saveGate=Completer<void>();
  final enter=outcome(c.sessions.enterWorkspace(c.b)); await c.ws.saveEntered.future;
  final old=c.launcher.processes.single.pid;
  final restarting=c.engine.restart();
  await until(()=>childRows().any((r)=>r['pid']==old && r['type']=='abort'),'restart abort');
  release(c.ws.saveGate); check(await enter!=null,'old operation cancelled'); await restarting;
  check(c.launcher.cwds.length==2 && c.launcher.cwds.last==c.b,'replacement spawned B');
  check(c.launcher.exits.containsKey(old),'old exited');
  check(c.sessions.effectiveWorkspace==c.b && await c.ws.currentPath()==c.b,'new effective and desired B');
  check(c.engine.foregroundError.value==null,'new FGS accepted');
}
Future<void> renameStop(CaseContext c) async {
  await c.start(); c.hold('hold-name'); final pid=c.launcher.processes.single.pid;
  final rename=outcome(c.sessions.renameSession(c.sb,'fixed-name',backTo:c.sa));
  await until(()=>childRows().any((r)=>r['pid']==pid && r['type']=='set_session_name'),'rename held');
  await c.engine.stop(); check(await rename!=null,'rename cancelled');
  check(childRows().where((r)=>r['pid']==pid && r['type']=='switch_session').length==1,'no restore after stop');
  check(c.launcher.processes.length==1,'no replacement');
}
Future<void> fallbackStop(CaseContext c) async {
  await c.start(); c.hold('reject-switch'); c.native.stopGate=Completer<void>();
  final enter=c.sessions.enterWorkspace(c.b); await c.native.stopEntered.future;
  final stop=c.engine.stop(); release(c.native.stopGate);
  check(!(await enter).ok,'fallback cancelled by external stop'); await stop;
  check(c.launcher.processes.length==1 && !c.engine.isRunning,'external stop wins');
  check(await c.ws.currentPath()==c.b && c.sessions.effectiveWorkspace==null,'saved B but offline');
}
Future<void> stopStart(CaseContext c) async {
  await c.start(); c.native.stopGate=Completer<void>();
  final old=c.launcher.processes.single.pid; final stop=c.engine.stop();
  await c.native.stopEntered.future;
  check(c.engine.status.value==EngineStatus.stopping && !c.engine.canStart,'both views start disabled during cleanup');
  final start=c.engine.start(); release(c.native.stopGate); await stop; await start;
  check(c.launcher.exits.containsKey(old),'old exited before replacement');
  check(c.launcher.processes.length==2 && !c.launcher.exits.containsKey(c.launcher.processes.last.pid),'new child alive');
}
Future<void> tailReset(CaseContext c) async {
  await c.start();
  check((await c.engine.rpc({'type':'tail'}))['data']['tail']=='received','reset EOF tail received');
  c.marker.failRemoval=true;
  final failure=await outcome(c.engine.stop());
  check('$failure'.contains('controlled marker removal failure'),'only marker failed after pipe cleanup');
  check(c.engine.status.value==EngineStatus.stopping,'reset starts from stopping');
  await c.engine.forceReset();
  check(c.engine.status.value==EngineStatus.stopped && c.engine.canStart,'forceReset recovered');
  await c.start();
}
Future<void> tail(CaseContext c) async {
  await c.start(); final result=await c.engine.rpc({'type':'tail'});
  check(result['data']['tail']=='received','EOF tail completed pending');
  await c.engine.stop();
}

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  root=await EngineSetup.supportDir();
  await File('${root.path}/fixed_engine.cjs').writeAsString(await rootBundle.loadString('assets/fixed_engine.cjs'));
  record('ready',{'root':root.path,'network':'permission removed','engine':'fixed script, no pi'});
  runApp(const MaterialApp(home:ProbePage()));
}
class ProbePage extends StatefulWidget {
  const ProbePage({super.key});
  @override State<ProbePage> createState()=>_ProbePageState();
}
class _ProbePageState extends State<ProbePage> {
  bool busy=false;
  String result='READY - isolated package; no network; no model';
  CaseContext? active;
  Future<void> runSuite() async {
    setState(()=>busy=true); var passed=0;
    final cases=<String,Future<void> Function(CaseContext)>{'serial_A_B':serial,
      'start_workspace':startWorkspace,'restart_save':restartSave,'rename_stop':renameStop,
      'fallback_stop':fallbackStop,'stop_start':stopStart,'exit_tail':tail,'tail_force_reset':tailReset};
    for(final entry in cases.entries) {
      final c=CaseContext(); active=c;
      record('case-begin',{'name':entry.key});
      try {
        await c.init(entry.key); await entry.value(c).timeout(const Duration(seconds:20));
        await c.cleanup(); passed++; record('case-pass',{'name':entry.key});
      } catch(e,st) {
        record('case-fail',{'name':entry.key,'error':'$e','stack':'$st'});
        try { await c.cleanup(); } catch(e) { record('cleanup-error',{'error':'$e'}); }
        break;
      }
      if(mounted) setState(()=>result='$passed / ${cases.length}');
    }
    final forbidden=childRows().where((r)=>['prompt','steer','follow_up','MODEL_FORBIDDEN'].contains(r['type'])).length;
    record('suite-done',{'passed':passed,'total':cases.length,'modelCalls':forbidden});
    if(mounted) setState(()=>result='RESULT $passed/${cases.length}; model calls $forbidden');
    active=null; if(mounted) setState(()=>busy=false);
  }
  Future<void> startHold() async {
    setState(()=>busy=true);
    try {
      final c=CaseContext(); active=c; await c.init('FGS_INSPECT'); await c.start();
      record('inspection-ready',{'pid':c.launcher.processes.single.pid});
      setState(()=>result='FGS INSPECTION READY');
    } catch(e) { record('inspection-fail',{'error':'$e'}); }
    setState(()=>busy=false);
  }
  Future<void> stopHold() async {
    setState(()=>busy=true); await active?.cleanup(); active=null;
    record('inspection-stopped'); setState(() {busy=false;result='INSPECTION STOPPED';});
  }
  @override Widget build(BuildContext context)=>Scaffold(
    appBar:AppBar(title:const Text('PiPocket 1B - ISOLATED PROBE')),
    body:Padding(padding:const EdgeInsets.all(24),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
      Text(result,style:const TextStyle(fontSize:22)), const SizedBox(height:20),
      Wrap(spacing:16,children:[
        ElevatedButton(onPressed:busy||active!=null?null:runSuite,child:const Text('RUN SUITE')),
        ElevatedButton(onPressed:busy||active!=null?null:startHold,child:const Text('START FGS INSPECTION')),
        ElevatedButton(onPressed:busy||active==null?null:stopHold,child:const Text('STOP INSPECTION')),
      ]),const SizedBox(height:16),
      const Text('Controlled gates. Production managers unchanged. Fixed JSONL child. Separate app data.'),
      Expanded(child:ValueListenableBuilder<List<String>>(valueListenable:lines,builder:(context,value,child)=>
        ListView(children:value.reversed.take(35).map((s)=>Text(s,style:const TextStyle(fontSize:13))).toList()))),
    ])));
}
