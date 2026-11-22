'use strict';
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const { syncBuiltinESMExports } = require('node:module');
const { promisify } = require('node:util');
const { randomBytes, createHmac } = require('node:crypto');

// The caller must provide an exclusively owned directory; no argv or env is logged.
function install(directory) {
  const filename = path.join(directory, `spawn-${process.pid}-${randomBytes(8).toString('hex')}.jsonl`);
  const fd = fs.openSync(filename, 'wx', 0o600);
  let sequence = 0;
  const binaryKey = randomBytes(32);
  const allowed = new Set(['node', 'nodejs', 'node.exe', 'libnode.so', 'git', 'git.exe', 'tsc',
    'typescript-language-server', 'ast-grep', 'sg', 'libast_grep.so', 'libbash.so', 'sh', 'bash',
    'npm', 'npx', 'python', 'python3', 'rg', 'fd', 'which', 'getconf', 'env', 'file', 'uname',
    'pwd', 'sleep', 'stat', 'find', 'xargs', 'sed', 'awk']);
  const safeFlags = new Set(['--version', '--stdio', '--help', '-v', '-V']);
  const safeErrors = new Set(['ENOENT', 'EACCES', 'EPERM', 'EINVAL', 'ENOTDIR', 'ETIMEDOUT',
    'EMFILE', 'ENFILE', 'EAGAIN', 'ERR_INVALID_ARG_TYPE', 'ERR_INVALID_ARG_VALUE']);
  function sourceFrames() {
    try { return String(new Error().stack || '').split('\n').map((line) => {
      const normalized = line.replaceAll('\\', '/');
      const lens = normalized.match(/(?:^|\/)pi-lens\/dist\/index\.js:(\d+):(\d+)/);
      if (lens) {
        const source = normalized.includes('/pipocket-lens-assets/npm/node_modules/pi-lens/dist/index.js:')
          ? 'managed' : normalized.includes('/npm/pipocket-extensions/node_modules/pi-lens/dist/index.js:')
            ? 'bundled' : 'other';
        return { frame: `pi-lens/dist/index.js:${lens[1]}:${lens[2]}`, source };
      }
      const engine = line.match(/(?:^|[\\/])pi-apk[\\/]dist[\\/]([A-Za-z0-9_./-]+\.js):(\d+):(\d+)/);
      const fixed = new Set(['cli.js', 'modes/rpc/rpc-mode.js', 'modes/rpc/rpc-client.js', 'core/agent-session.js']);
      return engine && fixed.has(engine[1]) ? { frame: `pi-apk/dist/${engine[1]}:${engine[2]}:${engine[3]}`, source: 'engine' } : null;
    }).filter(Boolean).slice(0, 8); } catch { return []; }
  }
  function record(row) {
    try {
      fs.writeSync(fd, JSON.stringify({ sequence: ++sequence, pid: process.pid,
        monotonicNs: process.hrtime.bigint().toString(), ...row }) + '\n');
    } catch { /* Diagnostic I/O must never change the original call. */ }
  }
  for (const method of ['spawn', 'spawnSync', 'execFile', 'execFileSync', 'exec', 'execSync']) {
    const original = cp[method];
    const invoke = (fn, receiver, args, variant) => {
      let binary = '<other>', binaryHash = null, argCount = 0, flags = [];
      try {
        const rawName = method === 'exec' || method === 'execSync' || typeof args[0] !== 'string' ? '' : path.basename(args[0]);
        binary = allowed.has(rawName) ? rawName : '<other>';
        if (rawName) binaryHash = createHmac('sha256', binaryKey).update(rawName).digest('hex');
        const vector = Array.isArray(args[1]) ? args[1] : [];
        argCount = vector.length;
        flags = vector.filter((value) => typeof value === 'string' && safeFlags.has(value));
      } catch { /* Preserve the original validation and thrown error. */ }
      const call = `${process.pid}-${++sequence}`;
      const locations = sourceFrames();
      record({ event: 'before', call, method, variant, binary, binaryHash, argCount, flags,
        frames: locations.map((location) => location.frame), frameOwners: locations.map((location) => location.source) });
      try {
        const result = Reflect.apply(fn, receiver, args);
        record({ event: 'return', call, method, variant, childPid: Number.isInteger(result?.pid) ? result.pid : null });
        return result;
      } catch (error) {
        let code = null;
        try { code = safeErrors.has(error?.code) ? error.code : '<other>'; } catch {}
        record({ event: 'throw', call, method, variant, code });
        throw error;
      }
    };
    const wrapped = function (...args) { return invoke(original, this, args, 'direct'); };
    if (typeof original[promisify.custom] === 'function') {
      Object.defineProperty(wrapped, promisify.custom, { configurable: true,
        value: function (...args) { return invoke(original[promisify.custom], this, args, 'promisified'); } });
    }
    cp[method] = wrapped;
  }
  syncBuiltinESMExports();
  record({ event: 'installed' });
  return filename;
}
module.exports = { install };
