/// 工作区路径纯函数（ISSUE-029/033）——无 flutter 依赖，可被纯 dart 测试直接 import。
///
/// 抽出的原因同 key_parse.dart：workspace_manager.dart import 了 flutter/services
/// 与 shared_preferences，纯 dart 脚本一 import 就连坐 dart:ui 跑不了，原来的
/// verify-workspace.dart 只能抄实现（抄写体必然漂移）。
library;

import 'dart:io';
import 'dart:math';

/// 复刻 pi 的 `getDefaultSessionDirPath` 的 slug 部分：
/// `<agentDir>/sessions/--<cwd 去掉开头 /、把 / : \ 换成 ->--`
///
/// 必须与 pi 一致，否则种出来的 session 文件会落在 pi 找不到的目录里
/// —— 那样切过去之后"新会话写在哪"就跟"会话列表扫哪"对不上了。
String sessionSlug(String cwd) {
  final stripped = cwd.replaceFirst(RegExp(r'^[/\\]'), '');
  return '--${stripped.replaceAll(RegExp(r'[/\\:]'), '-')}--';
}

/// 把 **App 自有目录** 的既有前缀解析成真实路径，再把不存在的尾段原样拼回。
///
/// 为什么需要：Android 应用命名空间里 `/data/user/0` 等是系统别名链接；
/// 安全校验（safe_paths.canonicalNoLinks）会逐级拒绝符号链接，于是像
/// `<data>/pihome/sessions` 这种 App 自己的路径也会被误拒，导致 /cd 永远失败
/// （真实错误："不允许符号链接：/data/user/0"）。这里只用于 App 自己拥有的
/// 目录（pihome/sessions）；用户提供的路径仍走 canonicalNoLinks + requireWithin
/// 的严格校验，不用本函数放松安全门。
String canonicalizeOwnedPath(String path) {
  var absolute = File(path).absolute.uri.normalizePath().toFilePath();
  final missing = <String>[];
  var cursor = absolute;
  while (FileSystemEntity.typeSync(cursor, followLinks: false) ==
      FileSystemEntityType.notFound) {
    missing.add(File(cursor).uri.pathSegments.last);
    final parent = File(cursor).parent.path;
    if (parent == cursor) throw ArgumentError('路径无法解析');
    cursor = parent;
  }
  var resolved = FileSystemEntity.isDirectorySync(cursor)
      ? Directory(cursor).resolveSymbolicLinksSync()
      : File(cursor).resolveSymbolicLinksSync();
  for (final part in missing.reversed) {
    resolved = '$resolved${Platform.pathSeparator}$part';
  }
  return resolved;
}

/// uuidv7 形状（48bit 毫秒时间戳 + 版本/variant 位）。
/// pi 只用正则校验 id 形状，但排序按时间戳，所以保持 v7 前缀更稳妥。
String uuidv7(DateTime t, [Random? rng]) {
  final r = rng ?? Random();
  final ms = t.millisecondsSinceEpoch.toRadixString(16).padLeft(12, '0');
  String hex(int n) =>
      List.generate(n, (_) => r.nextInt(16).toRadixString(16)).join();
  return '${ms.substring(0, 8)}-${ms.substring(8, 12)}-7${hex(3)}'
      '-8${hex(3)}-${hex(12)}';
}

String jsonString(String s) {
  final esc = s
      .replaceAll(r'\', r'\\')
      .replaceAll('"', r'\"')
      .replaceAll('\n', r'\n')
      .replaceAll('\r', r'\r')
      .replaceAll('\t', r'\t');
  return '"$esc"';
}

/// 造一个「空 session」文件的字节内容 + 文件名（ISSUE-029 机制 1）。
///
/// 只有头行就够：pi 的 `SessionManager.open` 只读头行拿 cwd，
/// 空会话切过去之后再 `new_session` 就会落在新目录的 sessions 里。
/// 版本号必须等于 pi 的 `CURRENT_SESSION_VERSION`（0.85.1 = 3）。
({String name, String body}) craftSession({required String cwd, DateTime? at, Random? rng}) {
  final now = (at ?? DateTime.now()).toUtc();
  final iso = now.toIso8601String();
  final id = uuidv7(now, rng);
  final stamp = iso.replaceAll(RegExp(r'[:.]'), '-');
  return (
    name: '${stamp}_$id.jsonl',
    body: '{"type":"session","version":3,"id":"$id",'
        '"timestamp":"$iso","cwd":${jsonString(cwd)}}',
  );
}
