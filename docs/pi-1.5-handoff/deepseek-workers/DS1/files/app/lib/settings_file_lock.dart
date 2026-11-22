/// 共同 settings 文件的跨进程锁协作（DS1，2026-11-05）。
///
/// 背景（FACT）：settings.json 至少有三个写者 —— App（SettingsManager 与启动期注入）、
/// pi 1.5.0 自身（FileSettingsStorage，pi-apk/dist/core/settings-manager.js:117-179）
/// 与固定 pi-powerline-footer（index.ts 的 writePowerlineSetting）。
/// pi 的写者用 proper-lockfile 的 mkdir 锁（锁路径 = `<file>.lock`、realpath:false、
/// stale=10s、重试 10×20ms）。App 侧只做进程内队列/原子 rename 仍会丢另一进程写入的字段。
///
/// 为什么用 Node 辅助进程而不是纯 Dart 实现同协议（实测，2026-11-05）：
/// ① Dart 的 Directory.create() 对已存在目录静默成功（不抛 EEXIST），拿不到 mkdir 的原子性；
/// ② Dart 的 Directory 没有 setLastModified，无法像 proper-lockfile 那样刷新锁目录 mtime；
/// ⇒ 纯 Dart 既无法安全抢锁也无法正确判陈旧，只能复用 pi 资产自带的 proper-lockfile。
///
/// 进程边界（架构约束）：辅助进程一律由 EngineService.settingsTransaction 启动（唯一受控
/// 辅助进程入口）；本库只实现协议，不 import Flutter、不自己 Process.start。
library;

import 'dart:async';
import 'dart:convert';
import 'dart:io';

/// 辅助进程内运行的锁事务程序（CommonJS，argv = node -e `<program>` `<piCliPath>` `<settingsPath>`）。
///
/// stdout 协议（逐行 JSON）：
/// 1. 持锁后输出 {"text": 原文 | null}；
/// 2. 原文不是合法 UTF-8 时输出 {"invalidUtf8": true} 并退出 3（App 侧按坏文件拒绝并备份）；
/// 3. 读入 {"next": 新全文 | null}：null = 放弃写入；字符串 = 校验为 JSON 对象后 temp+rename
///    原子落盘；与原文逐字相同时跳过落盘；
/// 4. 成功后输出 {"committed": true} 并退出 0。
/// 退出码：0 = 已提交/放弃；2 = 锁、读、写或校验失败；3 = 协议被截断/畸形、坏 UTF-8。
/// 锁释放：任何路径都在 finally 释放；stdin 提前关闭（App 进程退出）时同样释放后退出。
const String settingsLockProgram = r"""
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
const lockfile = require('node:module').createRequire(process.argv[1])('proper-lockfile');
const file = process.argv[2];
const send = (value) => process.stdout.write(JSON.stringify(value) + '\n');
(async () => {
  const input = readline.createInterface({ input: process.stdin });
  const messages = input[Symbol.asyncIterator]();
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const release = await lockfile.lock(file, {
    realpath: false,
    stale: 10000,
    retries: { retries: 250, minTimeout: 20, maxTimeout: 20, randomize: false },
  });
  let temp = null;
  try {
    const originalBytes = fs.existsSync(file) ? fs.readFileSync(file) : null;
    let text = null;
    if (originalBytes !== null) {
      try { text = new TextDecoder('utf-8', { fatal: true }).decode(originalBytes); }
      catch (_) { send({ invalidUtf8: true }); process.exitCode = 3; return; }
    }
    send({ text: text });
    const message = await messages.next();
    if (message.done) { process.exitCode = 3; return; }
    let payload;
    try { payload = JSON.parse(message.value); }
    catch (_) { process.exitCode = 3; return; }
    if (!payload || !Object.prototype.hasOwnProperty.call(payload, 'next')) {
      process.exitCode = 3;
      return;
    }
    const next = payload.next;
    if (next === null) { send({ committed: true, skipped: true }); return; }
    if (typeof next !== 'string') { process.exitCode = 3; return; }
    const decoded = JSON.parse(next);
    if (!decoded || typeof decoded !== 'object' || Array.isArray(decoded)) {
      process.exitCode = 2;
      return;
    }
    if (next === text) { send({ committed: true, skipped: true }); return; }
    fs.mkdirSync(path.dirname(file), { recursive: true });
    temp = file + '.tmp-' + process.pid + '-' + Date.now();
    const mode = fs.existsSync(file) ? fs.statSync(file).mode : 0o600;
    fs.writeFileSync(temp, next, { flag: 'wx', mode: mode });
    fs.renameSync(temp, file);
    temp = null;
    send({ committed: true });
  } finally {
    if (temp !== null && fs.existsSync(temp)) { try { fs.unlinkSync(temp); } catch (_) {} }
    try { await release(); } catch (_) {}
    input.close();
  }
})().catch((error) => {
  try { process.stderr.write((error && error.stack ? error.stack : String(error)) + '\n'); } catch (_) {}
  process.exitCode = 2;
});
""";

/// 原文不是合法 UTF-8（与 ConfigStore.readText 同类损坏）。
class SettingsFileInvalidUtf8Exception implements Exception {
  const SettingsFileInvalidUtf8Exception();
  @override
  String toString() => 'settings 文件不是合法 UTF-8';
}

/// 锁事务失败（锁忙/超时、辅助进程退出、协议截断或写入错误）。
class SettingsLockException implements Exception {
  SettingsLockException(this.message);
  final String message;
  @override
  String toString() => message;
}

/// 把已由 EngineService 启动的辅助进程当作一次「持锁读改写」事务执行。
/// [change] 返回 null 表示放弃写入；返回与原文相同也跳过落盘。
Future<void> runLockedSettingsTransaction(
  Process process,
  String? Function(String? text) change, {
  Duration timeout = const Duration(seconds: 30),
}) async {
  final errors = StringBuffer();
  final stderrDone = process.stderr.transform(utf8.decoder).listen((chunk) {
    if (errors.length < 8192) errors.write(chunk);
  }).asFuture<void>();
  final lines = StreamIterator(
      process.stdout.transform(utf8.decoder).transform(const LineSplitter()));
  var timedOut = false;
  final watchdog = Timer(timeout, () {
    timedOut = true;
    process.kill();
  });
  Object? failure;
  StackTrace? failureTrace;
  try {
    if (!await lines.moveNext()) {
      throw SettingsLockException(
          'settings 锁辅助进程在读事务前退出：${errors.toString().trim()}');
    }
    final frame = _frame(lines.current);
    if (frame['invalidUtf8'] == true) {
      throw const SettingsFileInvalidUtf8Exception();
    }
    if (!frame.containsKey('text')) {
      throw SettingsLockException('settings 锁辅助进程协议缺 text 字段');
    }
    final next = change(frame['text'] as String?);
    process.stdin.writeln(jsonEncode({'next': next}));
    var committed = false;
    if (await lines.moveNext()) {
      committed = _frame(lines.current)['committed'] == true;
    }
    if (!committed) {
      throw SettingsLockException(
          'settings 锁辅助进程未确认提交：${errors.toString().trim()}');
    }
  } catch (error, trace) {
    failure = error;
    failureTrace = trace;
  } finally {
    watchdog.cancel();
    try { await process.stdin.close(); } catch (_) {}
    try { await lines.cancel(); } catch (_) {}
    var exit = -1;
    try {
      exit = await process.exitCode.timeout(const Duration(seconds: 5));
    } on TimeoutException {
      process.kill(ProcessSignal.sigkill);
      try {
        exit = await process.exitCode.timeout(const Duration(seconds: 3));
      } catch (_) {}
    }
    await stderrDone.timeout(const Duration(seconds: 1), onTimeout: () {});
    if (failure == null) {
      if (timedOut) {
        failure = SettingsLockException('settings 锁事务超时（${timeout.inSeconds}s）');
        failureTrace = StackTrace.current;
      } else if (exit != 0) {
        failure = SettingsLockException(
            'settings 锁辅助进程失败（exit $exit）：${errors.toString().trim()}');
        failureTrace = StackTrace.current;
      }
    }
  }
  if (failure != null) {
    Error.throwWithStackTrace(failure, failureTrace ?? StackTrace.current);
  }
}

Map<String, dynamic> _frame(String line) {
  try {
    final decoded = jsonDecode(line);
    if (decoded is Map<String, dynamic>) return decoded;
  } on FormatException {
    // 落到统一协议错误。
  }
  throw SettingsLockException('settings 锁辅助进程协议畸形：$line');
}
