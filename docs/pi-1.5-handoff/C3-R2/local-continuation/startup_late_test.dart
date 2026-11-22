import 'dart:async';
import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'engine_lifecycle_test.dart' as f;

class DelayLauncher extends f.Launcher {
  final seenCommand = Completer<Map<String, dynamic>>();
  @override
  Future<Process> start(String executable, List<String> arguments,
      {required String workingDirectory, required Map<String, String> environment}) async {
    final p = await super.start(executable, arguments,
      workingDirectory: workingDirectory, environment: environment) as f.LocalProcess;
    p.receive = (command) {
      if (command['type'] == 'get_commands') {
        if (!seenCommand.isCompleted) seenCommand.complete(command);
      } else if (command['id'] != null) {
        p.emit({'type':'response','id':command['id'],'success':true,'data':{}});
      }
    };
    return p;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('late command response after original ten-second timeout is published', () async {
    final fx = f.Fixture();
    final launcher = DelayLauncher();
    final svc = EngineService(launcher: launcher, startupIo: fx.startup, platform: fx.native);
    try {
      await svc.start();
      final cmd = await launcher.seenCommand.future.timeout(const Duration(seconds: 3));
      final initialVersion = svc.commandsVersion.value;
      final watch = Stopwatch()..start();
      await Future<void>.delayed(const Duration(milliseconds: 11200));
      launcher.processes.single.emit({'type':'response','id':cmd['id'],'success':true,
        'data':{'commands':[{'name':'late-probe'}]}});
      await f.tick(150);
      expect(watch.elapsed, greaterThan(const Duration(seconds: 10)));
      expect(svc.piCommands.map((e)=>e['name']), contains('late-probe'));
      expect(svc.commandsVersion.value, greaterThan(initialVersion));
    } finally {
      await svc.stop();
      for (final p in launcher.processes) { await p.dispose(); }
      await fx.dispose();
    }
  }, timeout: const Timeout(Duration(seconds: 40)));
}
