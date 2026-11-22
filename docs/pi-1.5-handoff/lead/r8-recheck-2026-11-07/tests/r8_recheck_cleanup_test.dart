import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_orphan_cleanup.dart';
import 'package:pipocket/engine_service.dart';

import 'engine_lifecycle_test.dart' as fixture;
import 'settings_override.dart';

class ObservationTree extends EngineProcessTree {
  ObservationTree({this.failAt, this.omitRootAt, this.wrongRootAt});
  final int? failAt;
  final int? omitRootAt;
  final int? wrongRootAt;
  int reads = 0;
  int kills = 0;
  bool childAlive = true;

  @override
  Future<List<EngineProcessRow>> snapshot() async {
    reads++;
    if (reads == failAt) throw StateError('controlled observation failure');
    return [
      if (reads != omitRootAt)
        EngineProcessRow(pid: 100, ppid: 1, sid: 10,
            startTime: reads == wrongRootAt ? 999 : 20, uid: 200),
      if (childAlive)
        const EngineProcessRow(pid: 201, ppid: 100, sid: 10, startTime: 30, uid: 200),
    ];
  }

  @override
  Future<bool> kill(int pid) async {
    expect(pid, 201);
    kills++;
    childAlive = false;
    return true;
  }
}

class ReusedPidTree extends EngineProcessTree {
  int reads = 0;
  int kills = 0;
  bool unrelatedAlive = true;

  @override
  Future<List<EngineProcessRow>> snapshot() async {
    reads++;
    return [
      const EngineProcessRow(pid: 100, ppid: 1, sid: 10, startTime: 20, uid: 200),
      if (unrelatedAlive)
        EngineProcessRow(pid: 201, ppid: 100, sid: 10,
            startTime: reads <= 3 ? 30 : 99, uid: 200),
    ];
  }

  @override
  Future<bool> kill(int pid) async {
    kills++;
    unrelatedAlive = false;
    return true;
  }
}

EngineService makeService(fixture.Fixture f, ObservationTree tree) => EngineService(
    launcher: f.launcher, startupIo: f.startup, platform: f.native,
    settingsTransactionOverride: skipSettingsTransaction, processTree: tree);

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('a failed post-stop observation is retried before reset succeeds', () async {
    final f = fixture.Fixture();
    final tree = ObservationTree(failAt: 3);
    final service = makeService(f, tree);
    try {
      await service.start();
      expect(await fixture.outcome(service.stop()), isNotNull);
      expect(await fixture.outcome(service.forceReset()), isNull);
      expect(tree.childAlive, isFalse, reason: 'reset must retry the unconfirmed child cleanup');
      expect(tree.kills, 1);
    } finally {
      await f.dispose();
    }
  });

  test('a missing pre-stop snapshot cannot become a successful reset', () async {
    final f = fixture.Fixture();
    final tree = ObservationTree(failAt: 2);
    final service = makeService(f, tree);
    try {
      await service.start();
      expect(await fixture.outcome(service.stop()), isNotNull);
      expect(await fixture.outcome(service.forceReset()), isNotNull,
          reason: 'an exited root cannot recreate a lost ownership snapshot');
      expect(tree.childAlive, isTrue);
      expect(tree.kills, 0);
    } finally {
      await f.dispose();
    }
  });

  test('a missing root in the pre-stop snapshot cannot report a clean stop', () async {
    final f = fixture.Fixture();
    final tree = ObservationTree(omitRootAt: 2);
    final service = makeService(f, tree);
    try {
      await service.start();
      expect(await fixture.outcome(service.stop()), isNotNull,
          reason: 'the snapshot cannot attribute descendants without the root identity');
      expect(tree.childAlive, isTrue);
      expect(tree.kills, 0);
    } finally {
      await f.dispose();
    }
  });

  test('a changed root generation cannot report a clean stop', () async {
    final f = fixture.Fixture();
    final tree = ObservationTree(wrongRootAt: 2);
    final service = makeService(f, tree);
    try {
      await service.start();
      expect(await fixture.outcome(service.stop()), isNotNull,
          reason: 'a different root generation cannot prove the original cleanup');
      expect(tree.childAlive, isTrue);
      expect(tree.kills, 0);
    } finally {
      await f.dispose();
    }
  });

  test('a child pid reused after selection is checked before kill', () async {
    final f = fixture.Fixture();
    final tree = ReusedPidTree();
    final service = EngineService(launcher: f.launcher, startupIo: f.startup,
        platform: f.native, settingsTransactionOverride: skipSettingsTransaction,
        processTree: tree);
    try {
      await service.start();
      expect(await fixture.outcome(service.stop()), isNull);
      expect(tree.kills, 0, reason: 'the observed pid now belongs to another generation');
      expect(tree.unrelatedAlive, isTrue);
    } finally {
      await f.dispose();
    }
  });
}
