/**
 * 零 token RPC 探针：验证 pi-subagents 在 `--mode rpc`（PiPocket 走的通道）下能否加载并注册命令。
 * - 隔离 agent 目录（PI_CODING_AGENT_DIR），不碰用户状态；
 * - 只发 `get_commands`（本地命令表），**不发任何 prompt**（零模型调用）；
 * - 打印注册命令里的 /subagents* 与 stderr 前若干行。
 */
import { spawn } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';

const PI_CLI = 'F:\\Pi\\node_modules\\@earendil-works\\pi-coding-agent\\dist\\bundle\\cli.js';
const EXT = 'C:\\Users\\12648\\.pi\\agent\\npm\\node_modules\\pi-subagents\\index.js';
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pisub-probe-'));
const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'pisub-cwd-'));

const args = ['--mode', 'rpc', '--no-extensions', '--no-skills', '--no-prompt-templates',
  '--extension', EXT, '--approve', '--no-session'];
const env = {
  ...process.env,
  PI_CODING_AGENT_DIR: tmp,
  HOME: tmp,
  PI_SKIP_VERSION_CHECK: '1',
};

console.log('[probe] agentDir=', tmp);
console.log('[probe] spawned:', process.execPath, PI_CLI, args.join(' '));
const proc = spawn(process.execPath, [PI_CLI, ...args], { cwd, env, stdio: ['pipe', 'pipe', 'pipe'] });

let out = '';
let err = '';
const seen = [];
proc.stdout.on('data', (d) => {
  out += d.toString();
  for (const line of out.split('\n')) {
    if (!line.trim()) continue;
    try {
      const f = JSON.parse(line);
      seen.push(f.type ?? '?');
      if (f.type === 'response' && f.command === 'get_commands') {
        const cmds = (f.data?.commands ?? []).map((c) => c.name ?? c.command ?? JSON.stringify(c).slice(0, 40));
        const sub = cmds.filter((c) => /subagent/i.test(String(c)));
        console.log('[probe] get_commands ok; total=', cmds.length, ' subagent-ish=', sub.length);
        console.log('[probe] subagent commands:', JSON.stringify(sub));
      }
      if (f.type === 'response') {
        console.log('[probe] response id=', f.id, 'command=', f.command, 'success=', f.success);
      }
    } catch { /* 非 JSON 行忽略 */ }
  }
  out = out.slice(out.lastIndexOf('\n') + 1);
});
proc.stderr.on('data', (d) => { err += d.toString(); });

setTimeout(() => {
  proc.stdin.write(JSON.stringify({ type: 'get_commands', id: 'cmd1' }) + '\n');
}, 2500);

setTimeout(() => {
  console.log('[probe] frame types seen:', JSON.stringify(seen.slice(0, 12)));
  console.log('[probe] stderr (first 1200 chars):');
  console.log(err.slice(0, 1200) || '(empty)');
  try { proc.kill('SIGKILL'); } catch { /* ignore */ }
  process.exit(0);
}, 12000);
