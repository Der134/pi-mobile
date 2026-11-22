import 'dart:async';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'engine_lifecycle_test.dart' as life;
import 'settings_override.dart';

class WriteFailSink implements IOSink {
  @override void add(List<int> data) => throw StateError('controlled write failure');
  @override dynamic noSuchMethod(Invocation invocation) => super.noSuchMethod(invocation);
}

class HoldProbeLauncher extends life.Launcher {
  @override Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final p = await super.start(executable, arguments, workingDirectory: workingDirectory, environment: environment) as life.LocalProcess;
    p.receive = (command) {
      if (command['type'] == 'get_state' || command['id'] == null) return;
      p.emit({'type':'response','id':command['id'],'command':command['type'], 'success':true,'data':{'commands':<dynamic>[]}});
    };
    return p;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('write failure cannot leave superseded readiness check running', () async {
    final root = Directory.systemTemp.createTempSync('readiness-r6-write-red-');
    final launcher = HoldProbeLauncher();
    File('${root.path}/cli.js').writeAsStringSync('fixture');
    File('${root.path}/libnode.so').writeAsStringSync('fixture');
    final svc=EngineService(launcher:launcher,startupIo:life.Startup(root),platform:life.Native(root),settingsTransactionOverride:skipSettingsTransaction);
    try {
      await svc.start();
      final p=launcher.processes.single;
      await p.saw('get_state').timeout(const Duration(seconds:5));
      expect(svc.rpcReadiness.value,EngineRpcReadiness.checking);
      final old=p.commands.firstWhere((c)=>c['type']=='get_state')['id'];
      final sink=p.stdin;
      p.stdin=WriteFailSink();
      final failure=await life.outcome(svc.rpc({'type':'get_state'}));
      p.stdin=sink;
      expect(failure,isA<RpcNotWrittenException>());
      final sentinel=svc.events.firstWhere((e)=>e['type']=='readiness_probe_sentinel');
      p.emit({'type':'response','id':old,'command':'get_state','success':true,'data':<String,dynamic>{}});
      p.emit({'type':'readiness_probe_sentinel'});
      await sentinel.timeout(const Duration(seconds:5));
      await life.tick(30);
      expect(svc.rpcReadiness.value, isNot(EngineRpcReadiness.checking), reason:'newer request failed and older result has completed');
    } finally {
      await life.outcome(svc.stop()).timeout(const Duration(seconds:5),onTimeout:()=>null);
      for (final p in launcher.processes) { await p.dispose(); }
      if(root.existsSync()) root.deleteSync(recursive:true);
    }
  });
}
