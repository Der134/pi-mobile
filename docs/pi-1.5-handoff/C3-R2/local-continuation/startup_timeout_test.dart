import 'dart:async';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_service.dart';
import 'engine_lifecycle_test.dart' as f;
import 'startup_late_test.dart' as late_fixture;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('candidate rejects frame after 60s timeout and explicit retry succeeds', () async {
    final fx = f.Fixture();
    final launcher = late_fixture.DelayLauncher();
    final svc = EngineService(launcher:launcher, startupIo:fx.startup, platform:fx.native);
    try {
      await svc.start();
      final first = await launcher.seenCommand.future.timeout(const Duration(seconds:3));
      final sw = Stopwatch()..start();
      await Future<void>.delayed(const Duration(milliseconds:61200));
      final proc=launcher.processes.single;
      proc.emit({'type':'response','id':first['id'],'success':true,
        'data':{'commands':[{'name':'expired-probe'}]}});
      await f.tick(150);
      expect(sw.elapsed, greaterThan(const Duration(seconds:60)));
      expect(svc.piCommands.map((e)=>e['name']), isNot(contains('expired-probe')));
      expect(proc.commands.where((c)=>c['type']=='get_commands').length, 1,
        reason:'observe whether the candidate auto-retries after timeout');
      final pending=svc.refreshCommands();
      await f.tick(100);
      final requests=proc.commands.where((c)=>c['type']=='get_commands').toList();
      expect(requests.length,2);
      expect(requests.last['id'], isNot(first['id']));
      proc.emit({'type':'response','id':requests.last['id'],'success':true,
        'data':{'commands':[{'name':'retry-probe'}]}});
      await pending;
      expect(svc.piCommands.map((e)=>e['name']),contains('retry-probe'));
    } finally {
      await svc.stop();
      for (final p in launcher.processes) { await p.dispose(); }
      await fx.dispose();
    }
  }, timeout: const Timeout(Duration(seconds:90)));
}
