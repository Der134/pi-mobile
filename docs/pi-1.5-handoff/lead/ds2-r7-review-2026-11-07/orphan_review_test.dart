import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_orphan_cleanup.dart';
import 'package:pipocket/engine_service.dart';
import 'engine_lifecycle_test.dart' as fixture;
import 'settings_override.dart';

class RefusingTree extends EngineProcessTree {
  RefusingTree({this.failRead = false});
  final bool failRead;
  final attempts = <int>[];
  @override
  Future<List<EngineProcessRow>> snapshot() async {
    if (failRead) throw StateError('controlled process observation failure');
    return const [
      EngineProcessRow(pid: 100, ppid: 1, sid: 10, startTime: 20, uid: 200),
      EngineProcessRow(pid: 201, ppid: 100, sid: 10, startTime: 30, uid: 200),
    ];
  }
  @override
  Future<bool> kill(int pid) async {
    attempts.add(pid);
    return false;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  for (final failRead in [false, true]) {
    test(failRead ? 'process observation failure cannot report clean stop'
        : 'refused descendant kill cannot report clean stop', () async {
      final f = fixture.Fixture();
      final tree = RefusingTree(failRead: failRead);
      final service = EngineService(launcher: f.launcher, startupIo: f.startup,
          platform: f.native, settingsTransactionOverride: skipSettingsTransaction,
          processTree: tree);
      try {
        await service.start();
        final result = await fixture.outcome(service.stop());
        if (!failRead) expect(tree.attempts, [201]);
        expect(result, isNotNull,
            reason: 'cleanup failure must be visible rather than a successful clean stop');
      } finally {
        await f.dispose();
      }
    });
  }
  test('pre-stop parent generation cannot adopt an older child row', () {
    const root = EngineProcessRow(pid: 100, ppid: 1, sid: 10, startTime: 40, uid: 200);
    const staleChild = EngineProcessRow(pid: 201, ppid: 100, sid: 10, startTime: 30, uid: 200);
    expect(engineDescendantsToKill(before: const [root, staleChild],
        after: const [staleChild], rootPid: 100, uid: 200, keepPids: {100}), isEmpty,
        reason: 'a child created before its observed parent generation is not owned by that generation');
  });
}
