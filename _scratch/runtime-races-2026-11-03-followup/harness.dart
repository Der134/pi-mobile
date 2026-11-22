import 'dart:async';
import 'dart:io' hide Process;
import 'package:flutter/services.dart';
import 'lib/engine_service.dart';
import 'lib/engine_setup.dart';
import 'lib/session_manager.dart';
import 'lib/workspace_manager.dart';
import 'process_adapter.dart';

final svc = EngineService.instance;
void check(bool ok, String label) {
  print('${ok ? 'ASSERT_OK' : 'ASSERT_FAIL'} $label');
  if (!ok) throw StateError(label);
}
Future<void> until(bool Function() condition) async {
  final end = DateTime.now().add(const Duration(seconds: 4));
  while (!condition()) {
    if (DateTime.now().isAfter(end)) throw TimeoutException('condition');
    await Future<void>.delayed(const Duration(milliseconds: 2));
  }
}
Future<void> settle() => Future<void>.delayed(const Duration(milliseconds: 20));

Future<void> main(List<String> args) async {
  final root = Directory.current.createTempSync('case-');
  EngineSetup.root = root.path.replaceAll('\\', '/');
  MethodChannel.nativeDir = EngineSetup.root;
  Directory('${root.path}/pihome').createSync();
  for (final name in ['libnode.so', 'cli.js']) {
    File('${root.path}/$name').writeAsStringSync('placeholder - never executed');
  }
  final clock = Stopwatch()..start();
  svc.status.addListener(() => print('TRACE t=${clock.elapsedMilliseconds}ms status=${svc.status.value.name}'));
  final caseName = args.single;
  print('CASE $caseName');
  try {
    if (caseName == 'serial_control' || caseName == 'stop_restart_in_delay') {
      await svc.start(); await settle();
      final old = Process.all.single;
      var stopReturned = false;
      final stopping = svc.stop().then((_) {
        stopReturned = true;
        print('TRACE t=${clock.elapsedMilliseconds}ms stop returned');
      });
      if (caseName == 'serial_control') {
        await stopping; await settle();
        await svc.start(); await settle();
        final current = Process.all.last;
        check(!old.alive && current.alive && svc.isRunning && MethodChannel.foreground &&
            Process.killedPids.length == 1 && Process.killedPids.single == old.pid,
            'CONTROL serial stop/start kills old only and leaves new running');
      } else {
        await until(() => Process.commands.any((c) => c['type'] == 'abort'));
        check(!stopReturned && svc.status.value == EngineStatus.stopped && Process.killedPids.isEmpty,
            'stop is waiting after abort, before its actual 300ms timer ends');
        print('TRACE t=${clock.elapsedMilliseconds}ms start new while stop waits');
        await svc.start();
        final current = Process.all.last;
        check(!stopReturned && current != old && current.alive && svc.isRunning,
            'new start completed before old stop returned');
        print('TRACE t=${clock.elapsedMilliseconds}ms new start completed pid=${current.pid}');
        await stopping; await settle();
        print('OBS old=${old.pid} oldAlive=${old.alive} new=${current.pid} newAlive=${current.alive} killed=${Process.killedPids} status=${svc.status.value.name} foreground=${MethodChannel.foreground}');
        check(Process.killedPids.length == 1 && Process.killedPids.single == current.pid && old.alive && !current.alive &&
            svc.status.value == EngineStatus.crashed && !MethodChannel.foreground,
            'REPRO R04-C: old stop kills new process, leaves old alive and loses running state');
        final rejected = await svc.rpc({'type': 'get_state'}).then((_) => 'success', onError: (Object e) => '$e');
        check(rejected == '引擎未运行', 'RPC rejected after wrong-process kill');
      }
    } else {
      final ws = WorkspaceManager.instance;
      final sessions = SessionManager.instance;
      // On Windows a drive-rooted /Users/... path resolves on the current C: drive.
      // Prove it aliases this exact temporary directory before any validation writes.
      check(RegExp(r'^[A-Za-z]:/').hasMatch(EngineSetup.root), 'Windows temporary path has a drive prefix');
      final slashRoot = EngineSetup.root.substring(2);
      check(Directory(slashRoot).resolveSymbolicLinksSync() == root.resolveSymbolicLinksSync(),
          'slash-rooted path resolves to the exact isolated temporary directory');
      final a = '$slashRoot/A'; final b = '$slashRoot/B';
      Directory(a).createSync(); Directory(b).createSync();
      await ws.setCurrentPath(a); svc.cwdOverride = a;
      final gate = Completer<void>();
      Future<void>? starting;
      if (caseName == 'enter_before_cwd_capture') {
        EngineSetup.supportGate = gate;
        starting = svc.start();
        check(svc.status.value == EngineStatus.starting && Process.all.isEmpty,
            'start suspended before cwd capture');
      } else if (caseName == 'enter_after_cwd_capture') {
        MethodChannel.nativeGate = gate;
        MethodChannel.nativeReached = Completer<void>();
        starting = svc.start();
        await MethodChannel.nativeReached!.future;
        check(svc.status.value == EngineStatus.starting && Process.all.isEmpty,
            'start suspended at nativeLibraryDir, after cwd capture and before spawn');
      } else if (caseName != 'enter_before_start') {
        throw ArgumentError(caseName);
      }
      final entered = await sessions.enterWorkspace(b);
      print('OBS enterResult ok=${entered.ok} message=${entered.message} status=${svc.status.value.name}');
      check(entered.ok && await ws.currentPath() == b && svc.cwdOverride == b,
          'real workspace validation succeeded and currentPath/override now select B');
      check(!File('$b/.pipocket-write-probe').existsSync(), 'validation write probe removed');
      if (starting != null) { gate.complete(); await starting; } else { await svc.start(); }
      await settle();
      final proc = Process.all.single;
      final stored = await ws.currentPath();
      print('OBS spawnCwd=${proc.cwd} currentPath=$stored override=${svc.cwdOverride} enteredPath=${sessions.enteredPath} status=${svc.status.value.name}');
      check(svc.isRunning && proc.alive && !Process.commands.any((c) => c['type'] == 'switch_session'),
          'one running process and no runtime session switch command');
      if (caseName == 'enter_after_cwd_capture') {
        check(proc.cwd == a && stored == b && svc.cwdOverride == b,
            'REPRO R05-start: process starts in captured A while selected workspace/override are B');
      } else {
        check(proc.cwd == b && stored == b && svc.cwdOverride == b,
            'CONTROL selecting B before cwd capture starts process in B');
      }
    }
  } finally {
    await svc.stop();
    for (final p in Process.all) { await p.cleanup(); }
    await settle();
    root.deleteSync(recursive: true);
    print('CLEANUP case directory removed; all child processes terminated');
  }
}
