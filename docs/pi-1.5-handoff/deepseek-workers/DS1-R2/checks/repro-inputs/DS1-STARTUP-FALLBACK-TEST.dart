import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/config_store.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/settings_file_lock.dart';

Future<void> tick([int ms = 20]) => Future<void>.delayed(Duration(milliseconds: ms));

class InputConsumer implements StreamConsumer<List<int>> {
  InputConsumer(this.receive);
  final void Function(List<int>) receive;
  @override
  Future<void> addStream(Stream<List<int>> stream) async {
    await for (final bytes in stream) { receive(bytes); }
  }

  @override
  Future<void> close() async {}
}

class LocalProcess implements Process {
  LocalProcess(this.pid) {
    stdin = IOSink(InputConsumer((bytes) {
      buffer += utf8.decode(bytes);
      while (buffer.contains('\n')) {
        final split = buffer.indexOf('\n');
        final command = jsonDecode(buffer.substring(0, split)) as Map<String, dynamic>;
        buffer = buffer.substring(split + 1);
        if (command['id'] == null) continue;
        emit({'type': 'response', 'id': command['id'], 'success': true,
          'data': {'commands': <dynamic>[], 'value': 'fixed'}});
      }
    }));
  }
  String buffer = '';
  final out = StreamController<List<int>>();
  final err = StreamController<List<int>>();
  final exited = Completer<int>();
  @override final int pid;
  @override late IOSink stdin;
  @override Stream<List<int>> get stdout => out.stream;
  @override Stream<List<int>> get stderr => err.stream;
  @override Future<int> get exitCode => exited.future;
  void emit(Map<String, dynamic> frame) {
    if (!out.isClosed) out.add(utf8.encode('${jsonEncode(frame)}\n'));
  }
  void finish() {
    if (!exited.isCompleted) exited.complete(0);
    if (!out.isClosed) unawaited(out.close());
    if (!err.isClosed) unawaited(err.close());
  }
  @override bool kill([ProcessSignal signal = ProcessSignal.sigterm]) { finish(); return true; }
  Future<void> dispose() async { finish(); await stdin.close(); }
}

class FakeStartup extends EngineStartupIo {
  FakeStartup(this.support, this.piCliPath, this.npmCliPath);
  final Directory support;
  final String piCliPath;
  final String npmCliPath;
  @override Future<Directory> supportDir() async => support;
  @override Future<File> piCli() async => File(piCliPath);
  @override Future<File> npmCli() async => File(npmCliPath);
  @override Future<void> ensureLibs() async {}
  @override Future<void> extractNpm() async {}
}

class FakeNative extends EnginePlatform {
  FakeNative(this.nativeDir);
  final String nativeDir;
  @override Future<String> nativeLibraryDir() async => nativeDir;
  @override Future<void> notificationPermission() async {}
  @override Future<void> startForeground() async {}
  @override Future<void> stopForeground() async {}
}

class FakeLauncher extends EngineProcessLauncher {
  final processes = <LocalProcess>[];
  @override Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final p = LocalProcess(300 + processes.length);
    processes.add(p);
    return p;
  }
}

String holderProgram() => r"""
const fs = require('node:fs');
const lockfile = require('node:module').createRequire(process.argv[1])('proper-lockfile');
const file = process.argv[2];
const holdMs = Number(process.argv[3]);
const release = lockfile.lockSync(file, { realpath: false, stale: 10000 });
try {
  const settings = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
  settings.holderProbe = 1;
  fs.writeFileSync(file, JSON.stringify(settings, null, 2));
  const until = Date.now() + holdMs;
  while (Date.now() < until) {}
} finally {
  release();
}
""";

Future<void> main() async {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('startup must not bare-write when lock helper dependency is unavailable', () async {
    final root = Directory(Platform.environment['DS1_REPRO_ROOT']!)..createSync(recursive:true);
    final support=Directory('${root.path}/support')..createSync(recursive:true);
    final native=Directory('${root.path}/native')..createSync(recursive:true);
    final node=Platform.environment['DS1_NODE']!;
    final cli=Platform.environment['DS1_PI_CLI']!;
    final invalidCli=File('${root.path}/invalid-cli.js')..writeAsStringSync('// fixture existing CLI with unavailable proper-lockfile');
    File(node).copySync('${native.path}/libnode.so');
    final npm=File('${support.path}/npm/bin/npm-cli.js')..createSync(recursive:true)..writeAsStringSync('// own fixture');
    final settings=File('${support.path}/pihome/settings.json')..createSync(recursive:true);
    settings.writeAsStringSync('{"sentinel":42}');
    final before=settings.readAsStringSync();
    final held=File('${root.path}/pi-holding.flag');
    final program=File('${root.path}/pi-holder.mjs')..writeAsStringSync(r"""
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [sm, target, flag] = process.argv.slice(2);
const {FileSettingsStorage} = await import(pathToFileURL(sm));
const storage = new FileSettingsStorage(path.dirname(target),path.dirname(target));
storage.withLock('global',(text)=>{
 const data=JSON.parse(text); data.realPiWriter=1;
 fs.writeFileSync(flag,String(Date.now()));
 Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,9000);
 return JSON.stringify(data);
});
""");
    final holder=await Process.start(node,[program.path,Platform.environment['DS1_PI_SM']!,settings.path,held.path]);
    final holderErr=holder.stderr.transform(utf8.decoder).join();
    final holderOut=holder.stdout.drain<void>();
    final deadline=DateTime.now().add(const Duration(seconds:10));
    while(!held.existsSync()&&DateTime.now().isBefore(deadline)){await tick(20);}
    if(!held.existsSync()){holder.kill();throw StateError('real pi never locked: ${await holderErr}');}
    final service=EngineService(launcher:FakeLauncher(),startupIo:FakeStartup(support,invalidCli.path,npm.path),platform:FakeNative(native.path));
    Map<String,dynamic>? observation;
    Object? startFailure;
    final starting=service.start().catchError((Object e){startFailure=e;});
    try{
      final heldAt=int.parse(held.readAsStringSync());
      while(DateTime.now().millisecondsSinceEpoch-heldAt<7000){await tick(20);}
      observation={
        'realPiStillHoldsLock':Directory('${settings.path}.lock').existsSync(),
        'millisecondsSinceRealPiLock':DateTime.now().millisecondsSinceEpoch-heldAt,
        'before':before,
        'duringOtherWriterLock':settings.readAsStringSync(),
        'unlockedWriteObserved':settings.readAsStringSync()!=before,
      };
      final exit=await holder.exitCode;
      await holderOut;
      observation['piExit']=exit;
      observation['piStderr']=await holderErr;
      await starting;
      observation['afterBoth']=settings.readAsStringSync();
      observation['startError']=startFailure?.toString();
      observation['engineStatus']=service.status.value.name;
      File(Platform.environment['DS1_REPRO_RESULT']!).writeAsStringSync(const JsonEncoder.withIndent('  ').convert(observation));
      print('DS1-REAL-PI-TIMEOUT-OBSERVATION ${jsonEncode(observation)}');
      expect(observation['unlockedWriteObserved'],false,reason:'Another real pi holds settings.lock; startup must never write without that lock.');
    }finally{
      holder.kill();
      await service.stop();
    }
  });
}
