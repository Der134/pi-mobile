import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/engine_orphan_cleanup.dart';

EngineProcessRow row(int pid, int ppid, {int sid = 100, int uid = 200,
    required int startTime}) {
  return EngineProcessRow(pid: pid, ppid: ppid, sid: sid, uid: uid,
      startTime: startTime);
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('selects only same-session, same-uid engine descendants after exit', () {
    final before = [
      row(100, 1, startTime: 10),              // engine (root)
      row(200, 100, startTime: 20),            // LSP server, inherits session
      row(201, 200, startTime: 21),            // LSP helper, inherits session
      row(300, 100, sid: 300, startTime: 30),  // detached background runner
      row(400, 100, uid: 999, startTime: 40),  // other uid
      row(500, 100, startTime: 50),            // pid-reuse candidate
    ];
    final after = [
      row(100, 1, startTime: 10),
      row(200, 1, startTime: 20),
      row(201, 200, startTime: 21),
      row(300, 1, sid: 300, startTime: 30),
      row(400, 1, uid: 999, startTime: 40),
      row(500, 1, startTime: 999),             // same pid, different process
    ];
    expect(engineDescendantsToKill(before: before, after: after, rootPid: 100,
        uid: 200, keepPids: {100, 1234}), <int>[200, 201]);
  });

  test('keeps detached background runners alive', () {
    final before = [row(100, 1, startTime: 10), row(300, 100, sid: 300, startTime: 30)];
    final after = [row(300, 1, sid: 300, startTime: 30)];
    expect(engineDescendantsToKill(before: before, after: after, rootPid: 100,
        uid: 200, keepPids: const {}), isEmpty);
  });

  test('does not kill when ownership proof is missing', () {
    expect(engineDescendantsToKill(before: const [], after: const [], rootPid: 100,
        uid: 200, keepPids: const {}), isEmpty);
    final before = [row(100, 1, uid: 999, startTime: 10), row(200, 100, startTime: 20)];
    expect(engineDescendantsToKill(before: before,
        after: [row(200, 1, startTime: 20)], rootPid: 100, uid: 200,
        keepPids: const {}), isEmpty);
  });

  test('ProcEngineProcessTree parses /proc rows and tolerates vanished processes',
      () async {
    final root = Directory.systemTemp.createTempSync('fake-proc-');
    try {
      Directory('${root.path}/100').createSync();
      File('${root.path}/100/stat').writeAsStringSync(
          '100 (engine) S 1 100 100 0 -1 4194560 1 0 0 0 0 0 0 0 20 0 1 0 77 0 0');
      File('${root.path}/100/status').writeAsStringSync('Name:\tengine\nUid:\t200\t200\t200\t200\n');
      Directory('${root.path}/200').createSync();
      File('${root.path}/200/stat').writeAsStringSync(
          '200 (lsp) S 100 100 100 0 -1 4194560 1 0 0 0 0 0 0 0 20 0 1 0 88 0 0');
      File('${root.path}/200/status').writeAsStringSync('Uid:\t200\t200\t200\t200\n');
      Directory('${root.path}/999').createSync(); // stat missing, must be skipped
      final rows = await ProcEngineProcessTree(root: root.path).snapshot();
      expect(rows, hasLength(2));
      final engine = rows.singleWhere((r) => r.pid == 100);
      expect(engine.ppid, 1);
      expect(engine.sid, 100);
      expect(engine.startTime, 77);
      expect(engine.uid, 200);
      final lsp = rows.singleWhere((r) => r.pid == 200);
      expect(lsp.ppid, 100);
      expect(lsp.sid, 100);
      expect(lsp.startTime, 88);
      expect(lsp.state, 'S');
    } finally {
      root.deleteSync(recursive: true);
    }
  });
}
