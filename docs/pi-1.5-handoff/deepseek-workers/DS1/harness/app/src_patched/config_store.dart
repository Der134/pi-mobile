import 'dart:convert';
import 'dart:io';

class ConfigCorruptException implements Exception {
  ConfigCorruptException(this.path, this.backup);
  final String path;
  final String? backup;
  @override String toString() => '配置文件损坏，已拒绝写入：$path；${backup == null ? "备份失败，原文件未改写" : "原文备份：$backup"}';
}

/// One in-process queue per file; no queue is held while acquiring another file.
class ConfigStore {
  static final _queues = <String, Future<void>>{};
  static int _sequence = 0;

  static Map<String, dynamic> decode(File file, String? text) {
    if (text == null) return {};
    try {
      return jsonDecode(text) as Map<String, dynamic>;
    } on FormatException {
      return _corrupt(file);
    } on TypeError {
      return _corrupt(file);
    }
  }

  static Never _corrupt(File file) {
    final backup = '${file.path}.corrupt-${DateTime.now().microsecondsSinceEpoch}-${_sequence++}';
    try { file.copySync(backup); }
    on FileSystemException { throw ConfigCorruptException(file.path, null); }
    throw ConfigCorruptException(file.path, backup);
  }

  /// 锁事务在原文不是合法 UTF-8 时复用同一拒绝/备份语义（DS1）。
  static Never rejectCorrupt(File file) => _corrupt(file);

  static Future<String?> readText(File file) async {
    if (!file.existsSync()) return null;
    final bytes = await file.readAsBytes();
    try { return utf8.decode(bytes); }
    on FormatException { return _corrupt(file); }
  }

  static Future<Map<String, dynamic>> read(File file) async =>
      decode(file, await readText(file));

  /// [transaction] 非空时把读-改-写交给跨进程共同锁事务（DS1）：由注入方保证
  /// 与 pi 1.5.0 / powerline 使用同一 proper-lockfile 锁路径（`<file>.lock`、realpath=false）；
  /// change 在锁内、对锁内读到的原文执行；返回 null 表示放弃写入。
  static Future<void> update(File file, String? Function(String? text) change,
      {Future<void> Function(File, String? Function(String?))? transaction}) {
    final key = file.absolute.uri.normalizePath().toFilePath();
    final result = (_queues[key] ?? Future<void>.value()).then((_) async {
      if (transaction != null) {
        await transaction(file, (String? text) {
          decode(file, text);
          return change(text);
        });
        return;
      }
      final text = await readText(file);
      decode(file, text);
      final next = change(text);
      if (next == null || next == text) return;
      await atomicWrite(file, next);
    });
    final tail = result.then<void>((_) {}, onError: (Object _, StackTrace _) {});
    _queues[key] = tail;
    tail.then((_) { if (identical(_queues[key], tail)) _queues.remove(key); });
    return result;
  }

  static Future<void> atomicWrite(File file, String text) async {
    await file.parent.create(recursive: true);
    final temp = File('${file.path}.tmp-${DateTime.now().microsecondsSinceEpoch}-${_sequence++}');
    await temp.create(exclusive: true);
    try {
      await temp.writeAsString(text, flush: true);
      // Same-filesystem rename replaces the destination without deleting it first.
      await temp.rename(file.path);
    } finally {
      if (temp.existsSync()) await temp.delete();
    }
  }
}
