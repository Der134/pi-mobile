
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
