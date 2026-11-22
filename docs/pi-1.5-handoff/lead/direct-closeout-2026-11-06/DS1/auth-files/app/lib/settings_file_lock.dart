/// 共同 settings 文件的跨进程锁协作（DS1-R1，2026-11-05）。
///
/// 背景（FACT）：settings.json 至少有三个写者 —— App（SettingsManager 与启动期注入）、
/// pi 1.5.0 自身（FileSettingsStorage，pi-apk/dist/core/settings-manager.js:117-179）
/// 与固定 pi-powerline-footer（index.ts 的 writePowerlineSetting）。
/// pi 的写者用 proper-lockfile 的 mkdir 锁（锁路径 = `<file>.lock`、realpath:false、
/// stale=10s、重试 10×20ms）。App 侧只做进程内队列/原子 rename 仍会丢另一进程写入的字段。
///
/// 为什么用 Node 辅助进程而不是纯 Dart 实现同协议（实测，2026-11-05）：
/// ① Dart 的 Directory.create() 对已存在目录静默成功（不抛 EEXIST），拿不到 mkdir 的原子性；
/// ② Dart 的 Directory 没有 setLastModified，无法刷新/伪造锁目录 mtime；
/// ⇒ 纯 Dart 既无法安全抢锁也无法正确判陈旧，只能复用 pi 资产自带的 proper-lockfile。
///
/// 进程边界（架构约束）：辅助进程一律由 EngineService.settingsTransaction 启动（唯一受控
/// 辅助进程入口）；本库只实现协议，不 import Flutter、不自己 Process.start。
///
/// DS1-R1 生命周期修正（对应 leader 复审 R2）：辅助进程的 readline/stdin、锁、temp 全部
/// 收进同一 try/finally；**抢锁失败不再因为 stdin 未关而悬挂**：
///   - 锁预算 LOCK_BUDGET_MS = 5000ms（与 proper-lockfile 的 250×20ms 重试一致）；
///   - 收尾预算 CLEANUP_BUDGET_MS = 1000ms（关流/释放自己的锁/删除 temp）；
///   - 任何路径（require/锁/读/协议/写失败、stdin 提前 EOF、父进程退出）都在预算内自然退出，
///     不依赖父端 30s 看门狗；只释放**自己拿到**的锁，绝不关闭/删除他人的锁目录。
library;

import 'dart:async';
import 'dart:convert';
import 'dart:io';

/// 辅助进程内运行的锁事务程序（CommonJS，argv = node -e `<program>` `<piCliPath>` `<settingsPath>`）。
///
/// stdout 协议（逐行 JSON，与 DS1 保持一致）：
/// 1. 持锁后输出 `{"text": 原文 | null}`；
/// 2. 原文不是合法 UTF-8 时输出 `{"invalidUtf8": true}` 并退出 3（App 侧按坏文件拒绝并备份）；
/// 3. 读入 `{"next": 新全文 | null}`：null = 放弃写入；字符串 = 校验为 JSON 对象后 temp+rename
///    原子落盘；与原文逐字相同时跳过落盘；
/// 4. 成功后输出 `{"committed": true}` 并退出 0。
/// 退出码：0 = 已提交/放弃；2 = 锁、require、读、写或校验失败；3 = 协议被截断/畸形、坏 UTF-8。
/// 锁释放：只有成功拿到的锁才会在 finally 释放；失败路径不碰任何已有锁。
const String settingsLockProgram = r"""
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
const file = process.argv[2];
// 与 proper-lockfile 的 250 × 20ms 重试预算一致；失败必须在该预算后及时退出，不靠父端看门狗。
const LOCK_BUDGET_MS = 5000;
// pi FileAuthStorageBackend 的异步锁 stale=30s（默认心跳间隔15s）；不能用 settings 的10s误回收。
const LOCK_STALE_MS = path.basename(file) === 'auth.json' ? 30000 : 10000;
// 关流、清 temp、释放自己锁的收尾预算；与锁预算分开记录。
const CLEANUP_BUDGET_MS = 1000;
const send = (value) => { try { process.stdout.write(JSON.stringify(value) + '\n'); } catch (_) {} };
const log = (message) => { try { process.stderr.write(String(message) + '\n'); } catch (_) {} };
const budget = (work, ms) => Promise.race([
  Promise.resolve(work).catch(() => {}),
  new Promise((resolve) => {
    const timer = setTimeout(resolve, ms);
    if (timer.unref) timer.unref();
  }),
]);
// 父端在收到 committed 后可能先关掉读端；EPIPE 只是对端已不需要输出，
// 不能让它变成 unhandled 'error' 把正常提交误报成 exit 1。
process.stdout.on('error', () => {});
process.stderr.on('error', () => {});
const flush = (stream) => new Promise((resolve) => {
  try {
    if (stream.writableEnded || stream.destroyed) { resolve(); return; }
    stream.once('error', resolve);
    stream.write('', resolve);
  } catch (_) { resolve(); }
});
// 显式墙钟预算：proper-lockfile 的 retries 是“次数 × 标称间隔”，实际 wall time 会被定时器/
// 文件系统抖动放大（实测 250×20ms 约 7.8s）。这里用 retries:0 + 自有 20ms 退避，保证
// LOCK_BUDGET_MS 是真实可测的墙钟上限，且失败后立即可收尾。
const acquireWithinBudget = async (lockfile, target, budgetMs) => {
  const deadline = Date.now() + budgetMs;
  for (;;) {
    try {
      return await lockfile.lock(target, { realpath: false, stale: LOCK_STALE_MS, retries: 0 });
    } catch (error) {
      const code = error && error.code;
      if (code !== 'ELOCKED' || Date.now() >= deadline) throw error;
      await new Promise((resolve) => setTimeout(resolve, 20));
    }
  }
};
(async () => {
  let input = null;
  let release = null;
  let temp = null;
  let exitCode = 0;
  try {
    const lockfile = require('node:module').createRequire(process.argv[1])('proper-lockfile');
    input = readline.createInterface({ input: process.stdin });
    const messages = input[Symbol.asyncIterator]();
    fs.mkdirSync(path.dirname(file), { recursive: true });
    release = await acquireWithinBudget(lockfile, file, LOCK_BUDGET_MS);
    const originalBytes = fs.existsSync(file) ? fs.readFileSync(file) : null;
    let text = null;
    if (originalBytes !== null) {
      try { text = new TextDecoder('utf-8', { fatal: true }).decode(originalBytes); }
      catch (_) { send({ invalidUtf8: true }); exitCode = 3; return; }
    }
    send({ text: text });
    const message = await messages.next();
    if (message.done) { exitCode = 3; return; }
    let payload;
    try { payload = JSON.parse(message.value); }
    catch (_) { exitCode = 3; return; }
    if (!payload || !Object.prototype.hasOwnProperty.call(payload, 'next')) {
      exitCode = 3;
      return;
    }
    const next = payload.next;
    if (next === null) { send({ committed: true, skipped: true }); return; }
    if (typeof next !== 'string') { exitCode = 3; return; }
    const decoded = JSON.parse(next);
    if (!decoded || typeof decoded !== 'object' || Array.isArray(decoded)) {
      exitCode = 2;
      return;
    }
    if (next === text) { send({ committed: true, skipped: true }); return; }
    temp = file + '.tmp-' + process.pid + '-' + Date.now();
    const mode = fs.existsSync(file) ? fs.statSync(file).mode : 0o600;
    fs.writeFileSync(temp, next, { flag: 'wx', mode: mode });
    fs.renameSync(temp, file);
    temp = null;
    send({ committed: true });
  } catch (error) {
    log('settings-lock-helper failed: ' + (error && error.stack ? error.stack : String(error)));
    exitCode = 2;
  } finally {
    // 有界收尾：任何路径都关闭 stdin/readline、清理自己的 temp、只释放自己拿到的锁。
    try { if (input) input.close(); } catch (_) {}
    try { if (process.stdin && !process.stdin.destroyed) process.stdin.destroy(); } catch (_) {}
    if (temp !== null) {
      try { if (fs.existsSync(temp)) fs.unlinkSync(temp); } catch (_) {}
      temp = null;
    }
    if (release !== null) {
      const owned = release;
      release = null;
      await budget(owned(), CLEANUP_BUDGET_MS);
    }
    await budget(Promise.all([flush(process.stdout), flush(process.stderr)]), CLEANUP_BUDGET_MS);
    process.exitCode = exitCode;
  }
})().catch((error) => {
  log('settings-lock-helper crashed: ' + (error && error.stack ? error.stack : String(error)));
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
///
/// DS1-R1：helper 自己的 5s 锁预算失败后必须自行退出；父端这里只是兜底（[timeout]）。
/// 首帧缺失时先等 helper 退出并收齐 stderr，再报出「多少毫秒后、exit 多少、原因」。
Future<void> runLockedSettingsTransaction(
  Process process,
  String? Function(String? text) change, {
  Duration timeout = const Duration(seconds: 30),
}) async {
  final helperStartedAt = DateTime.now();
  final errors = StringBuffer();
  final stderrDone = process.stderr.transform(utf8.decoder).listen((chunk) {
    if (errors.length < 8192) errors.write(chunk);
  }).asFuture<void>();
  final lines = StreamIterator(
      process.stdout.transform(utf8.decoder).transform(const LineSplitter()));
  var timedOut = false;
  var missingFirstFrame = false;
  final watchdog = Timer(timeout, () {
    timedOut = true;
    process.kill();
  });
  Object? failure;
  StackTrace? failureTrace;
  try {
    if (!await lines.moveNext()) {
      missingFirstFrame = true;
    } else {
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
        throw SettingsLockException('settings 锁辅助进程未确认提交');
      }
    }
  } catch (error, trace) {
    failure = error;
    failureTrace = trace;
  } finally {
    watchdog.cancel();
    // 先关 stdin（helper 需要 EOF 才会走“放弃/截断”分支），等它自己退出并收尾，
    // 再取消 stdout 订阅。顺序反了会让 helper 在 flush 时收到 EPIPE，把成功提交误判为失败。
    try { await process.stdin.close(); } catch (_) {}
    var exit = -1;
    try {
      exit = await process.exitCode.timeout(const Duration(seconds: 5));
    } on TimeoutException {
      process.kill(ProcessSignal.sigkill);
      try {
        exit = await process.exitCode.timeout(const Duration(seconds: 3));
      } catch (_) {}
    }
    try { await lines.cancel(); } catch (_) {}
    await stderrDone.timeout(const Duration(seconds: 2), onTimeout: () {});
    final elapsedMs = DateTime.now().difference(helperStartedAt).inMilliseconds;
    final stderrText = errors.toString().trim();
    String detail(String head) =>
        stderrText.isEmpty ? head : '$head，stderr：$stderrText';
    if (failure == null) {
      if (missingFirstFrame) {
        failure = SettingsLockException(detail(
            'settings 锁辅助进程在 ${elapsedMs}ms 后退出（exit $exit）'));
        failureTrace = StackTrace.current;
      } else if (timedOut) {
        failure = SettingsLockException(
            'settings 锁事务超时（${timeout.inSeconds}s，辅助进程未在预算内结束）');
        failureTrace = StackTrace.current;
      } else if (exit != 0) {
        failure = SettingsLockException(detail(
            'settings 锁辅助进程失败（exit $exit，${elapsedMs}ms）'));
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
