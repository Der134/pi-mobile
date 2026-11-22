/**
 * 预演探针：给定 pi CLI 与扩展路径，跑 `--mode rpc` + `get_commands`，输出判定与 stderr 摘要。
 * 用法：node probe_staged.mjs <pi-cli.js> <extension-path> [label]
 */
import { spawn } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';

const [, , PI_CLI, EXT, LABEL = 'probe'] = process.argv;
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'staged-'));
const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'stagedcwd-'));
const env = { ...process.env, PI_CODING_AGENT_DIR: tmp, HOME: tmp, PI_SKIP_VERSION_CHECK: '1' };
delete env.NODE_PATH;                       // 关键：不借宿主 jiti，验证资产自带

const proc = spawn(process.execPath,
  [PI_CLI, '--mode', 'rpc', '--no-extensions', '--no-skills', '--no-prompt-templates',
    '--extension', EXT, '--approve', '--no-session'],
  { cwd, env, stdio: ['pipe', 'pipe', 'pipe'] });
let buf = '';
let err = '';
let verdict = '(no response)';
proc.stdout.on('data', (d) => {
  buf += d.toString();
  const lines = buf.split('\n');
  buf = lines.pop() ?? '';
  for (const line of lines) {
    if (!line.trim()) continue;
    try {
      const f = JSON.parse(line);
      if (f.type === 'response' && f.command === 'get_commands') {
        const cmds = (f.data?.commands ?? []).map((c) => c.name).filter(Boolean);
        verdict = `success=${f.success} total=${cmds.length} cmds=[${cmds.slice(0, 6).join(', ')}${cmds.length > 6 ? ', …' : ''}]`;
      }
    } catch { /* ignore */ }
  }
});
proc.stderr.on('data', (d) => { err += d.toString(); });
setTimeout(() => proc.stdin.write(JSON.stringify({ type: 'get_commands', id: 'c1' }) + '\n'), 3000);
setTimeout(() => {
  try { proc.kill('SIGKILL'); } catch { /* ignore */ }
  console.log(`### ${LABEL}`);
  console.log(`- verdict: ${verdict}`);
  console.log(`- stderr: ${err.trim().split('\n').slice(0, 6).join(' | ') || '(empty)'}`);
  process.exit(0);
}, 15000);
