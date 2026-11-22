#!/usr/bin/env node
// Disposable local spawn probe. No network, model, credentials, or package configuration.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const [rootArg, nonce] = process.argv.slice(2);
if (!rootArg || !/^[a-f0-9]{32}$/.test(nonce || '')) throw new Error('usage: node node-spawn-probe.cjs <owned-empty-dir> <32-hex-id>');
const root = fs.realpathSync(rootArg);
if (!fs.statSync(root).isDirectory()) throw new Error('probe root must exist');
const file = path.join(root, `probe-node-spawn-${nonce}.jsonl`);
const fd = fs.openSync(file, 'wx', 0o600);
const start = process.hrtime.bigint();
let sequence = 0;
function procStart() {
  try {
    const raw = fs.readFileSync('/proc/self/stat', 'utf8');
    return raw.slice(raw.lastIndexOf(')') + 2).trim().split(/\s+/)[19];
  } catch { return null; }
}
const ownStart = procStart();
function emit(type, extra = {}) {
  const item = { seq: ++sequence, type, pid: process.pid, ppid: process.ppid,
    starttime: ownStart, elapsedMs: Number((process.hrtime.bigint() - start) / 1000000n), ...extra };
  fs.writeSync(fd, JSON.stringify(item) + '\n');
}
emit('loaded', { node: process.version, platform: process.platform, arch: process.arch, exe: path.basename(process.execPath) });
const heartbeat = setInterval(() => emit('heartbeat'), 500);
setTimeout(() => {
  emit('before_spawn');
  try {
    const child = cp.spawn(process.execPath, ['-e', 'process.exit(0)'], {
      cwd: root, detached: process.platform !== 'win32', stdio: 'ignore', windowsHide: true,
    });
    emit('after_spawn', { childPid: child.pid ?? null });
    child.once('error', (error) => emit('child_error', { name: error.name, code: error.code ?? null }));
    child.once('exit', (code, signal) => emit('child_exit', { childPid: child.pid, code, signal }));
  } catch (error) {
    emit('spawn_threw', { name: error.name, code: error.code ?? null });
  }
}, 1700);
setTimeout(() => { clearInterval(heartbeat); emit('probe_end'); }, 5500);
