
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
