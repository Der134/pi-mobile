'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const { promisify } = require('node:util');
const root = process.argv[2];
assert(path.isAbsolute(root) && fs.statSync(root).isDirectory());
const preload = path.join(__dirname, 'preload.cjs');
const core = path.join(__dirname, 'trace-core.cjs');
const secret = 'sk-FAKE-NEVER-LOG-123456';

(async () => {
  const before = fs.readdirSync(root);
  const unowned = cp.spawnSync(process.execPath, ['--require', preload, '-e',
    "if(require('node:child_process').spawn.name !== 'spawn') process.exit(9)"],
    { env: { ...process.env, HOME: root, PI_POCKET_TRACE_ROOT: root } });
  assert.equal(unowned.status, 0);
  assert.deepEqual(fs.readdirSync(root), before);
  const baseline = cp.spawnSync(process.execPath, ['-e', 'process.stdout.write("probe-ok")', secret], { encoding: 'utf8' });
  assert.equal(baseline.status, 0);
  let originalError;
  try { cp.execFileSync('nonexistent-pipocket-binary-92d4', []); } catch (error) { originalError = error; }
  assert.equal(originalError?.code, 'ENOENT');

  const esmBefore = await import('node:child_process');
  const log = require(core).install(root);
  const esm = await import('node:child_process');
  assert.equal(esm.spawn, cp.spawn);
  assert.equal(esmBefore.spawn, cp.spawn);
  const sync = cp.spawnSync.call({ marker: true }, process.execPath,
    ['-e', 'process.stdout.write("probe-ok")', secret], { encoding: 'utf8' });
  assert.equal(sync.status, baseline.status);
  assert.equal(sync.stdout, baseline.stdout);
  const asyncResult = await new Promise((resolve, reject) => {
    const child = esm.spawn(process.execPath, ['-e', 'process.stdout.write("async-ok")', secret]);
    let text = '';
    child.stdout.on('data', (data) => { text += data; });
    child.on('error', reject);
    child.on('close', (code) => resolve({ child, code, text }));
  });
  assert.equal(asyncResult.code, 0);
  assert.equal(asyncResult.text, 'async-ok');
  assert(Number.isInteger(asyncResult.child.pid));
  const promise = promisify(cp.execFile)(process.execPath, ['-e', 'process.stdout.write("promise-ok")', secret]);
  assert(Number.isInteger(promise.child.pid));
  const result = await promise;
  assert.equal(result.stdout, 'promise-ok');
  let wrappedError;
  try { cp.execFileSync('nonexistent-pipocket-binary-92d4', []); } catch (error) { wrappedError = error; }
  assert.equal(wrappedError?.code, originalError.code);
  assert.equal(wrappedError?.constructor, originalError.constructor);

  const fake = path.join(root, 'fixture', 'pi-lens', 'dist');
  fs.mkdirSync(fake, { recursive: true });
  fs.writeFileSync(path.join(fake, 'index.js'),
    "module.exports = () => require('node:child_process').spawnSync(process.execPath, ['--version']);\n");
  assert.equal(require(path.join(fake, 'index.js'))().status, 0);
  const raw = fs.readFileSync(log, 'utf8');
  const rows = raw.trim().split('\n').map(JSON.parse);
  assert(!raw.includes(secret) && !raw.includes(root) && !raw.includes('probe-ok'));
  assert(rows.some((r) => r.event === 'before' && r.method === 'spawn'));
  assert(rows.some((r) => r.event === 'before' && r.method === 'spawnSync'));
  assert(rows.some((r) => r.event === 'before' && r.method === 'execFile' && r.variant === 'promisified'));
  assert(rows.some((r) => r.event === 'throw' && r.method === 'execFileSync' && r.code === 'ENOENT'));
  assert(rows.some((r) => r.frames?.some((f) => /^pi-lens\/dist\/index\.js:\d+:\d+$/.test(f))));
  console.log(JSON.stringify({ pass: true, platform: process.platform, unownedUnchanged: true,
    commonJsEsmSame: true, syncReturn: true, asyncReturn: true, promisifyReturn: true,
    preservedError: true, redaction: true, fixedSourceFrame: true, rows: rows.length }));
})().catch((error) => { console.error(error.stack); process.exitCode = 1; });
