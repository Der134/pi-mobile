import 'dart:async';
import 'dart:convert';
import 'dart:io' hide Process;
import 'package:flutter/services.dart';
import 'lib/engine_service.dart';
import 'lib/engine_setup.dart';
import 'lib/session_manager.dart';
import 'lib/workspace_manager.dart';
import 'process_adapter.dart';

final svc = EngineService.instance;
void check(bool ok, String label) { print('${ok ? 'ASSERT_OK' : 'ASSERT_FAIL'} $label'); if (!ok) throw StateError(label); }
Future<void> until(bool Function() f) async {
  final end = DateTime.now().add(const Duration(seconds:4));
  while (!f()) { if (DateTime.now().isAfter(end)) throw TimeoutException('condition'); await Future<void>.delayed(const Duration(milliseconds:2)); }
}
Future<void> settle() => Future<void>.delayed(const Duration(milliseconds:20));
Future<void> main(List<String> args) async {
  final root = Directory.current.createTempSync('case-');
  EngineSetup.root = root.path.replaceAll('\\','/');
  MethodChannel.nativeDir = EngineSetup.root;
  Directory('${root.path}/pihome').createSync();
  for (final name in ['libnode.so','cli.js']) { File('${root.path}/$name').writeAsStringSync('placeholder - never executed'); }
  svc.status.addListener(() => print('TRACE status=${svc.status.value.name}'));
  final caseName = args.single;
  print('CASE $caseName');
  try {
    if (caseName == 'stop_during_start') {
      final gate = Completer<void>(); EngineSetup.supportGate = gate;
      final starting = svc.start();
      check(svc.status.value == EngineStatus.starting, 'start suspended before spawn');
      await svc.stop();
      print('OBS stop returned status=${svc.status.value.name} processes=${Process.all.length}');
      gate.complete(); await starting; await settle();
      check(svc.isRunning && Process.all.single.alive, 'REPRO R04: process starts after stop returned');
    } else if (caseName == 'old_exit_after_restart') {
      await svc.start(); await settle();
      Process.autoExitOnKill = false;
      final old = Process.all.single;
      await svc.stop();
      check(old.alive, 'old process has not reported exit after kill request');
      await svc.start(); await settle();
      final current = Process.all.last;
      final pending = svc.rpc({'type':'hold'}).then((_) => 'success', onError:(Object e) => '$e');
      await until(() => Process.commands.any((c)=>c['type']=='hold'));
      old.finishExit(); await settle();
      final result = await pending;
      print('OBS old=${old.pid} current=${current.pid} currentAlive=${current.alive} rpc=$result foreground=${MethodChannel.foreground}');
      check(current.alive && svc.status.value == EngineStatus.crashed && result.contains('引擎已退出') && !MethodChannel.foreground,
          'REPRO R04: old exit invalidates live new process and its pending RPC');
    } else if (caseName == 'session_serial' || caseName == 'session_interleave') {
      await svc.start(); await settle();
      final ws = WorkspaceManager.instance;
      final sessions = SessionManager.instance;
      final a = '${EngineSetup.root}/A'; final b = '${EngineSetup.root}/B';
      Directory(a).createSync(); Directory(b).createSync();
      final fa = '$a/session.jsonl'; final fb = '$b/session.jsonl';
      File(fa).writeAsStringSync('${jsonEncode({'type':'session','id':'a','cwd':a})}\n');
      File(fb).writeAsStringSync('${jsonEncode({'type':'session','id':'b','cwd':b})}\n');
      final reached = Completer<void>(); final release = Completer<void>();
      if (caseName == 'session_interleave') {
        await IOOverrides.runWithIOOverrides(() async {
          final first = sessions.switchSession(fa);
          await reached.future;
          print('TRACE A suspended reading real session header, before cwd synchronization');
          await sessions.switchSession(fb);
          print('TRACE B complete; release A header read');
          release.complete(); await first;
        }, _GatedIO(fa, reached, release));
      } else {
        await sessions.switchSession(fa); await sessions.switchSession(fb);
      }
      final stored = await ws.currentPath();
      print('OBS engineSession=${Process.actualSession} engineCwd=${Process.actualCwd} appSession=${sessions.currentSessionFile} storedCwd=$stored override=${svc.cwdOverride} entered=${sessions.enteredPath}');
      if (caseName == 'session_interleave') {
        check(Process.actualCwd == b && sessions.currentSessionFile == fb && stored == a && svc.cwdOverride == a,
            'REPRO R05: engine/session B but persisted cwd/override A');
      } else {
        check(Process.actualCwd == b && stored == b && svc.cwdOverride == b, 'CONTROL serialized sessions remain consistent');
      }
    } else if (caseName == 'framing_control') {
      await svc.start(); await settle();
      final proc = Process.all.single;
      final seen = <Map<String,dynamic>>[]; final sub = svc.events.listen(seen.add);
      final bytes = utf8.encode('{"type":"probe","text":"中文"}\r\n{"type":"probe","text":"two"}\nnot-json\n{"type":"probe","text":"tail"}');
      for (final byte in bytes) { proc.out.add([byte]); }
      proc.out.add(utf8.encode('\n{"type":"probe","text":"coalesced-1"}\n{"type":"probe","text":"coalesced-2"}'));
      await proc.out.close(); await settle();
      check(seen.length == 5 && seen.first['text']=='中文' && seen[2]['text']=='tail' && seen.last['text']=='coalesced-2' && svc.stdoutBuf.toString().contains('not-json'),
          'CONTROL real Utf8Decoder/LineSplitter preserve split bytes, CRLF, coalesced lines, EOF tail');
      await sub.cancel();
    } else if (caseName == 'tail_normal' || caseName == 'tail_before_listener' || caseName == 'tail_newline_before_listener') {
      Process.realMode = true;
      final gate = Completer<void>();
      if (caseName != 'tail_normal') MethodChannel.foregroundGate = gate;
      final starting = svc.start();
      await until(() => svc.isRunning);
      if (caseName == 'tail_normal') await starting;
      final result = svc.rpc({'type':caseName == 'tail_newline_before_listener' ? 'tail_probe_nl' : 'tail_probe'}).then((r)=>r['data']['marker'].toString(), onError:(Object e)=>'$e');
      final proc = Process.all.single;
      if (caseName != 'tail_normal') { await proc.exitCode; print('TRACE real child exited before stdout listener installed'); gate.complete(); await starting; }
      final value = await result;
      await settle();
      print('OBS rpc=$value childExit=${await proc.exitCode}');
      if (caseName != 'tail_normal') {
        check(value == '引擎已退出', 'REPRO tail response loses to exit cleanup before stdout drain');
      } else {
        check(value == 'FINAL-RESPONSE', 'CONTROL real process EOF tail resolves pending RPC');
      }
    } else if (caseName == 'serial_control') {
      await svc.start(); await settle(); final first = Process.all.single;
      await svc.stop(); await settle();
      check(!first.alive && svc.status.value == EngineStatus.stopped, 'CONTROL ordinary stop');
      await svc.start(); await settle();
      check(svc.isRunning && Process.all.last != first && MethodChannel.foreground, 'CONTROL ordinary restart');
    } else { throw ArgumentError(caseName); }
  } finally {
    await svc.stop();
    for (final p in Process.all) { await p.cleanup(); }
    await settle();
    root.deleteSync(recursive:true);
    print('CLEANUP case directory removed; all child processes terminated');
  }
}

final class _GatedIO extends IOOverrides {
  _GatedIO(this.target, this.reached, this.release);
  final String target;
  final Completer<void> reached;
  final Completer<void> release;
  @override File createFile(String path) {
    final file = super.createFile(path);
    return path == target ? _GatedFile(file, reached, release) : file;
  }
}
class _GatedFile implements File {
  _GatedFile(this.file, this.reached, this.release);
  final File file;
  final Completer<void> reached;
  final Completer<void> release;
  @override String get path => file.path;
  @override bool existsSync() => file.existsSync();
  @override Future<RandomAccessFile> open({FileMode mode = FileMode.read}) => file.open(mode: mode);
  @override List<String> readAsLinesSync({Encoding encoding = utf8}) => file.readAsLinesSync(encoding: encoding);
  @override Stream<List<int>> openRead([int? start, int? end]) async* {
    if (!reached.isCompleted) reached.complete();
    await release.future;
    yield* file.openRead(start, end);
  }
  @override dynamic noSuchMethod(Invocation invocation) => throw UnsupportedError('Unexpected File operation: ${invocation.memberName}');
}
