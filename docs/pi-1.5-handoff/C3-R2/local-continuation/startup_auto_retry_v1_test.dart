import 'dart:async';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'engine_lifecycle_test.dart' as f;
import 'startup_late_test.dart' as fixture;

class FastCommands extends EngineScheduler {
  @override
  Timer timer(Duration delay, void Function() action) {
    if (delay == const Duration(seconds: 60)) return Timer(const Duration(milliseconds: 180), action);
    if (delay == const Duration(seconds: 2)) return Timer(const Duration(milliseconds: 100), action);
    return super.timer(delay, action);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('timeout retries, late first frame is ignored, and retry result publishes', () async {
    final fx=f.Fixture(); final launcher=fixture.DelayLauncher();
    final svc=EngineService(launcher:launcher,startupIo:fx.startup,platform:fx.native,scheduler:FastCommands());
    try {
      await svc.start();
      final first=await launcher.seenCommand.future.timeout(const Duration(seconds:3));
      await f.tick(450);
      final p=launcher.processes.single;
      final requests=p.commands.where((c)=>c['type']=='get_commands').toList();
      expect(requests.length,greaterThanOrEqualTo(2),reason:'timed out command should retry automatically');
      final retry=requests.last;
      expect(retry['id'],isNot(first['id']));
      p.emit({'type':'response','id':first['id'],'success':true,'data':{'commands':[{'name':'stale'}]}});
      p.emit({'type':'response','id':retry['id'],'success':true,'data':{'commands':[{'name':'recovered'}]}});
      await f.tick(100);
      expect(svc.piCommands.map((e)=>e['name']),contains('recovered'));
      expect(svc.piCommands.map((e)=>e['name']),isNot(contains('stale')));
    } finally {
      await svc.stop();
      for (final p in launcher.processes) { await p.dispose(); }
      await fx.dispose();
    }
  },timeout:const Timeout(Duration(seconds:15)));
}
