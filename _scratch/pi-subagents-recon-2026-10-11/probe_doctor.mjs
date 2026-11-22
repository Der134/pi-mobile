/**
 * 零 token 第二探针：经 RPC 执行扩展命令 `/subagents-doctor`，取诊断原文。
 * 隔离 agent 目录（无凭证 ⇒ 即使被当作 prompt 也不会产生真实调用/费用）。
 */
import { spawn } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';

const PI_CLI = 'F:\\Pi\\node_modules\\@earendil-works\\pi-coding-agent\\dist\\bundle\\cli.js';
const EXT = 'C:\\Users\\12648\\.pi\\agent\\npm\\node_modules\\pi-subagents\\index.js';
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pisub-doc-'));
const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'pisub-cwd2-'));

const args = ['--mode', 'rpc', '--no-extensions', '--no-skills', '--no-prompt-templates',
  '--extension', EXT, '--approve', '--no-session'];
const env = { ...process.env, PI_CODING_AGENT_DIR: tmp, HOME: tmp, PI_SKIP_VERSION_CHECK: '1' };

const proc = spawn(process.execPath, [PI_CLI, ...args], { cwd, env, stdio: ['pipe', 'pipe', 'pipe'] });
const texts = [];
let buf = '';
const frames = [];
proc.stdout.on('data', (d) => {
  buf += d.toString();
  const lines = buf.split('\n');
  buf = lines.pop() ?? '';
  for (const line of lines) {
    if (!line.trim()) continue;
    try {
      const f = JSON.parse(line);
      frames.push(f);
      if (f.type === 'response' && f.command === 'prompt') {
        console.log('[probe2] prompt response success=', f.success, 'error=', f.error ?? '(none)');
      }
      const txt = JSON.stringify(f);
      if (f.type === 'message_end' || f.type === 'message_start') {
        const m = f.message ?? f;
        const c = m.content;
        const s = typeof c === 'string' ? c : Array.isArray(c) ? c.map((x) => x?.text ?? '').join('') : '';
        if (s) { texts.push(`[${f.type}] ${s}`); console.log('[probe2] ' + f.type + ' text:', s.slice(0, 3000)); }
      }
      if (f.method === 'setWidget' && f.widgetLines) {
        console.log('[probe2] widget lines:', JSON.stringify(f.widgetLines).slice(0, 1500));
      }
      if (/subagents-doctor|async|Async|background/i.test(txt) && txt.length < 4000) {
        console.log('[probe2] frame:', f.type, txt.slice(0, 1200));
      }
    } catch { /* ignore */ }
  }
});
let err = '';
proc.stderr.on('data', (d) => { err += d.toString(); });

setTimeout(() => {
  proc.stdin.write(JSON.stringify({ type: 'prompt', message: '/subagents-doctor' }) + '\n');
}, 3000);

setTimeout(() => {
  console.log('[probe2] frame types:', JSON.stringify([...new Set(frames.map((f) => f.type))]));
  console.log('[probe2] stderr:', err.slice(0, 800) || '(empty)');
  fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname.replace(/^\//, '')), 'doctor_report.txt'),
    texts.join('\n\n'), 'utf-8');
  try { proc.kill('SIGKILL'); } catch { /* ignore */ }
  process.exit(0);
}, 20000);
