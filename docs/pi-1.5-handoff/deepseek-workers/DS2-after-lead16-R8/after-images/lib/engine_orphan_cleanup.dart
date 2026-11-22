import 'dart:io';

/// One process-table row needed to prove ownership of an engine descendant.
class EngineProcessRow {
  const EngineProcessRow({
    required this.pid,
    required this.ppid,
    required this.sid,
    required this.startTime,
    required this.uid,
    this.state = '?',
  });

  final int pid;
  final int ppid;

  /// Session id (`stat` field 6). A detached background runner gets its own
  /// session via setsid, so it must never be reaped with the engine.
  final int sid;

  /// Process start time (`stat` field 22). Combined with pid this guards
  /// against killing an unrelated process that reused the pid.
  final int startTime;

  final int uid;

  /// Process state letter from `stat` field 3 ('S', 'R', 'Z', ...). A zombie is
  /// already dead even if `/proc` still lists it.
  final String state;

  @override
  String toString() =>
      'EngineProcessRow(pid: $pid, ppid: $ppid, sid: $sid, '
      'startTime: $startTime, uid: $uid, state: $state)';
}

/// Reads and kills processes. Injectable so host tests can prove the selection
/// without a real `/proc`.
abstract class EngineProcessTree {
  const EngineProcessTree();

  Future<List<EngineProcessRow>> snapshot();

  /// Sends SIGKILL to [pid]. Returns false when the process is already gone.
  Future<bool> kill(int pid);
}

/// Default implementation backed by `/proc` on Android/Linux.
///
/// On hosts without `/proc` (Windows test runners) [snapshot] returns an empty
/// list, so the cleanup is a no-op there.
class ProcEngineProcessTree extends EngineProcessTree {
  const ProcEngineProcessTree({this.root = '/proc'});

  final String root;

  @override
  Future<List<EngineProcessRow>> snapshot() async {
    final directory = Directory(root);
    if (!directory.existsSync()) return const [];
    final rows = <EngineProcessRow>[];
    for (final entity in directory.listSync(followLinks: false)) {
      if (entity is! Directory) continue;
      final pid = int.tryParse(entity.path.split(Platform.pathSeparator).last);
      if (pid == null) continue;
      final stat = _readStat(entity.path, pid);
      if (stat == null) continue;
      final uid = _readUid(entity.path);
      if (uid == null) continue;
      rows.add(EngineProcessRow(
        pid: pid,
        ppid: stat.ppid,
        sid: stat.sid,
        startTime: stat.startTime,
        uid: uid,
        state: stat.state,
      ));
    }
    return rows;
  }

  _StatFields? _readStat(String dir, int pid) {
    try {
      // Format: pid (comm) state ppid pgrp session tty ... starttime(field 22)
      final raw = File('$dir/stat').readAsStringSync();
      final close = raw.lastIndexOf(')');
      if (close < 0 || close + 2 > raw.length) return null;
      final fields = raw.substring(close + 2).split(' ');
      if (fields.length < 20) return null;
      return _StatFields(
        state: fields[0],
        ppid: int.parse(fields[1]),
        sid: int.parse(fields[3]),
        startTime: int.parse(fields[19]),
      );
    } on FileSystemException {
      return null; // The process exited while scanning.
    } on FormatException {
      return null;
    }
  }

  int? _readUid(String dir) {
    try {
      for (final line in File('$dir/status').readAsLinesSync()) {
        if (line.startsWith('Uid:')) {
          return int.tryParse(line.split(RegExp(r'\s+'))[1]);
        }
      }
    } on FileSystemException {
      return null;
    }
    return null;
  }

  @override
  Future<bool> kill(int pid) async {
    try {
      return Process.killPid(pid, ProcessSignal.sigkill);
    } on ArgumentError {
      return false;
    }
  }
}

class _StatFields {
  const _StatFields({required this.state, required this.ppid, required this.sid,
      required this.startTime});
  final String state;
  final int ppid;
  final int sid;
  final int startTime;
}

/// Pids that are engine descendants in the pre-stop snapshot **and** still
/// provably the same processes after the engine exited.
///
/// A process is reaped only when all of these hold:
///  * reachable from [rootPid] through the `before` ppid chain (descendant);
///  * same real uid as the engine;
///  * same session id as the engine (setsid'd background runs differ);
///  * same startTime as in `before` (guards pid reuse);
///  * the whole ppid chain is generation-consistent: no child may predate the
///    parent it was observed under, and when [rootStartTime] is supplied the
///    root must carry exactly that engine-start identity;
///  * not in [keepPids].
List<int> engineDescendantsToKill({
  required List<EngineProcessRow> before,
  required List<EngineProcessRow> after,
  required int rootPid,
  required int uid,
  required Set<int> keepPids,
  int? rootStartTime,
}) {
  final beforeByPid = {for (final row in before) row.pid: row};
  final root = beforeByPid[rootPid];
  if (root == null || root.uid != uid) return const [];
  if (rootStartTime != null && root.startTime != rootStartTime) return const [];
  final children = <int, List<EngineProcessRow>>{};
  for (final row in before) {
    children.putIfAbsent(row.ppid, () => []).add(row);
  }
  final descendants = <EngineProcessRow>[];
  final seen = <int>{rootPid};
  void visit(EngineProcessRow parent) {
    for (final child in children[parent.pid] ?? const <EngineProcessRow>[]) {
      if (!seen.add(child.pid)) continue;
      // A child created before the parent it was observed under cannot belong to
      // this generation; its own subtree is equally unattributable.
      if (child.startTime < parent.startTime) continue;
      descendants.add(child);
      visit(child);
    }
  }

  visit(root);
  final afterByPid = {for (final row in after) row.pid: row};
  final kill = <int>[];
  for (final row in descendants) {
    if (keepPids.contains(row.pid)) continue;
    final now = afterByPid[row.pid];
    if (now == null) continue;
    if (now.uid != uid || now.sid != root.sid) continue;
    if (now.startTime != row.startTime) continue;
    kill.add(row.pid);
  }
  kill.sort();
  return kill;
}
