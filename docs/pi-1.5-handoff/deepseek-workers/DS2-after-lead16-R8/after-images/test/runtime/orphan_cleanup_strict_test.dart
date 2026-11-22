import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_orphan_cleanup.dart';
import 'package:pipocket/engine_service.dart';

import 'engine_lifecycle_test.dart' as fixture;
import 'settings_override.dart';

/// Controlled process table: pid 100 is the fixture engine, 201 an auxiliary
/// child. Tests can make kills fail, throw, or leave a zombie row behind.
class StrictTree extends EngineProcessTree {
  StrictTree({this.failRead = false, this.killFailures = 0, this.killThrows = false,
      this.zombieChild = false});
  final bool failRead;
  int killFailures;
  final bool killThrows;
  final bool zombieChild;
  int killCalls = 0;
  bool childAlive = true;

  @override
  Future<List<EngineProcessRow>> snapshot() async {
    if (failRead) throw StateError('controlled process observation failure');
    return [
      const EngineProcessRow(
          pid: 100, ppid: 1, sid: 10, startTime: 20, uid: 200, state: 'S'),
      if (childAlive)
        EngineProcessRow(pid: 201, ppid: 100, sid: 10, startTime: 30, uid: 200,
            state: zombieChild ? 'Z' : 'S'),
    ];
  }

  @override
  Future<bool> kill(int pid) async {
    killCalls++;
    if (killThrows) throw StateError('controlled kill failure');
    if (killFailures > 0) {
      killFailures--;
      return false;
    }
    expect(pid, 201);
    childAlive = false;
    return true;
  }
}

EngineService makeService(fixture.Fixture f, StrictTree tree) => EngineService(
    launcher: f.launcher, startupIo: f.startup, platform: f.native,
    settingsTransactionOverride: skipSettingsTransaction, processTree: tree);

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('kill exception is a visible stop failure', () async {
    final f = fixture.Fixture();
    final tree = StrictTree(killThrows: true);
    final service = makeService(f, tree);
    try {
      await service.start();
      final result = await fixture.outcome(service.stop());
      expect(result, isNotNull);
      expect(tree.killCalls, 1);
    } finally {
      await f.dispose();
    }
  });

  test('a refused kill followed by natural exit is not a failure', () async {
    final f = fixture.Fixture();
    final tree = StrictTree(killFailures: 1, zombieChild: true);
    final service = makeService(f, tree);
    try {
      await service.start();
      expect(await fixture.outcome(service.stop()), isNull);
    } finally {
      await f.dispose();
    }
  });

  test('forceReset recovers after an unconfirmed auxiliary cleanup', () async {
    final f = fixture.Fixture();
    final tree = StrictTree(killFailures: 1);
    final service = makeService(f, tree);
    try {
      await service.start();
      final first = await fixture.outcome(service.stop());
      expect(first, isNotNull);
      final second = await fixture.outcome(service.forceReset());
      expect(second, isNull);
      expect(tree.childAlive, isFalse);
    } finally {
      await f.dispose();
    }
  });

  test('engine identity mismatch excludes every descendant', () async {
    const root = EngineProcessRow(
        pid: 100, ppid: 1, sid: 10, startTime: 40, uid: 200);
    const child = EngineProcessRow(
        pid: 201, ppid: 100, sid: 10, startTime: 50, uid: 200);
    expect(engineDescendantsToKill(before: const [root, child],
        after: const [child], rootPid: 100, uid: 200, keepPids: const {},
        rootStartTime: 999), isEmpty);
  });

  test('a grandchild older than its observed parent prunes its subtree', () async {
    const root = EngineProcessRow(pid: 100, ppid: 1, sid: 10, startTime: 10,
        uid: 200);
    const staleParent = EngineProcessRow(pid: 201, ppid: 100, sid: 10,
        startTime: 5, uid: 200);
    const grandchild = EngineProcessRow(pid: 202, ppid: 201, sid: 10,
        startTime: 30, uid: 200);
    expect(engineDescendantsToKill(before: const [root, staleParent, grandchild],
        after: const [staleParent, grandchild], rootPid: 100, uid: 200,
        keepPids: const {}), isEmpty);
  });
}
