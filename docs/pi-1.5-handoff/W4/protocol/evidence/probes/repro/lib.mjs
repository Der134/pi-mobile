import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

export const BASE = process.env.W4_BASE;
export const CLI = path.join(BASE, 'engine', 'pi-apk', 'dist', 'cli.js');

export function mkdirp(p) { fs.mkdirSync(p, { recursive: true }); }

export function isolatedEnv(agent, home, extra = {}) {
  const env = { ...process.env };
  for (const k of Object.keys(env)) {
    if (/API_KEY|TOKEN|SECRET|CREDENTIAL/i.test(k)) delete env[k];
  }
  env.PI_CODING_AGENT_DIR = agent;
  env.HOME = home;
  env.USERPROFILE = home;
  return Object.assign(env, extra);
}

export function startEngine({ tag, agent, home, cwd, args = [], cli = CLI, env = {} }) {
  mkdirp(agent); mkdirp(home); mkdirp(cwd);
  const proc = spawn(process.execPath, [cli, '--mode', 'rpc', '--no-session', '--offline', ...args], {
    cwd, env: isolatedEnv(agent, home, env), stdio: ['pipe', 'pipe', 'pipe'],
  });
  const transcript = [];
  const pending = new Map();
  let buf = '';
  let stderr = '';
  let stdoutRaw = '';
  proc.stdout.setEncoding('utf8');
  proc.stdout.on('data', (d) => {
    stdoutRaw += d;
    buf += d;
    let idx;
    while ((idx = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, idx).replace(/\r$/, '');
      buf = buf.slice(idx + 1);
      if (!line.trim()) continue;
      let obj;
      try { obj = JSON.parse(line); } catch { obj = { _unparsed: line }; }
      transcript.push({ t: Date.now(), dir: 'out', obj });
      if (obj.type === 'response' && obj.id && pending.has(obj.id)) {
        const p = pending.get(obj.id); pending.delete(obj.id);
        if (p.timer) clearTimeout(p.timer);
        p.resolve(obj);
      }
    }
  });
  proc.stderr.setEncoding('utf8');
  proc.stderr.on('data', (d) => { stderr += d; });
  const exited = new Promise((resolve) => proc.once('exit', (code, signal) => resolve({ code, signal })));
  function send(obj) {
    transcript.push({ t: Date.now(), dir: 'in', obj });
    proc.stdin.write(JSON.stringify(obj) + '\n');
  }
  function sendRaw(text) {
    transcript.push({ t: Date.now(), dir: 'in-raw', bytes: Buffer.byteLength(text) });
    proc.stdin.write(text);
  }
  let seq = 0;
  function request(obj, timeout = 30000) {
    const id = obj.id || (obj.id = 'r-' + tag + '-' + (++seq));
    return new Promise((resolve) => {
      const timer = setTimeout(() => {
        pending.delete(id);
        resolve({ type: 'timeout', id });
      }, timeout);
      pending.set(id, { resolve, timer });
      send(obj);
    });
  }
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  function close() { try { proc.stdin.end(); } catch {} }
  async function waitExit(ms = 8000) {
    return Promise.race([exited, sleep(ms).then(() => ({ code: 'timeout', signal: null }))]);
  }
  return { proc, transcript, send, sendRaw, request, sleep, close, waitExit, exited,
    getStderr: () => stderr, getStdoutRaw: () => stdoutRaw };
}

export async function finish(engine, outPath, extra = {}) {
  engine.close();
  const exit = await engine.waitExit();
  mkdirp(path.dirname(outPath));
  const lines = engine.transcript.filter((e) => e.dir === 'out').map((e) => e.obj);
  fs.writeFileSync(outPath, JSON.stringify({ ...extra, stderr: engine.getStderr(), exit, lines,
    transcript: engine.transcript }, null, 1));
  return { exit, stderrLines: engine.getStderr().split('\n').filter(Boolean).length, lines: lines.length };
}

export function chunkWrite(engine, text, sizes) {
  const buf = Buffer.from(text, 'utf8');
  let off = 0, i = 0;
  while (off < buf.length) {
    const n = Math.min(sizes[i % sizes.length], buf.length - off);
    engine.proc.stdin.write(buf.subarray(off, off + n));
    off += n; i++;
  }
}
