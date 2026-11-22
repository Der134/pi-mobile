/**
 * pi 1.0.4（App 同版本资产）× jiti 缺包 复现与修法验证（零 token、本机）。
 *
 * 场景 A：pi-apk 原样 + .ts 扩展  ⇒ 预期 Cannot find module 'jiti'
 * 场景 B：同一 pi-apk + NODE_PATH=<含 jiti 的 node_modules> ⇒ 预期扩展加载成功
 *
 * 每个场景都用 `get_commands` 判定（不发 prompt，零模型调用）。
 */
import { spawn } from 'node:child_process';
import * as fs from 'node:fs';
import * as os from 'node:os';
import * as path from 'node:path';

const HERE = path.dirname(new URL(import.meta.url).pathname.replace(/^\//, ''));
const PI_CLI = path.join(HERE, 'pi104', 'pi-apk', 'dist', 'bundle', 'cli.js');
const EXT = 'F:\\workspace\\pi-mobile\\pipocket\\fixtures\\uidemo2.ts';
const JITI_NODE_MODULES = path.join(HERE, 'jiti_nm', 'node_modules');   // 内含 jiti/
const OUT = [];

function run(label, extraEnv) {
  return new Promise((resolve) => {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pi104-'));
    const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'pi104cwd-'));
    const env = { ...process.env, PI_CODING_AGENT_DIR: tmp, HOME: tmp, PI_SKIP_VERSION_CHECK: '1', ...extraEnv };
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
            verdict = `get_commands success=${f.success} total=${cmds.length} has_uidemo2=${cmds.includes('uidemo2')}`;
          }
        } catch { /* ignore */ }
      }
    });
    proc.stderr.on('data', (d) => { err += d.toString(); });
    setTimeout(() => proc.stdin.write(JSON.stringify({ type: 'get_commands', id: 'c1' }) + '\n'), 2500);
    setTimeout(() => {
      try { proc.kill('SIGKILL'); } catch { /* ignore */ }
      const jitiErr = /Cannot find module 'jiti'/.test(err);
      const line = [
        `### ${label}`,
        `- verdict: ${verdict}`,
        `- jiti 缺失报错: ${jitiErr}`,
        `- stderr 摘要: ${err.trim().split('\n').slice(0, 4).join(' | ') || '(empty)'}`,
      ].join('\n');
      OUT.push(line);
      console.log(line);
      resolve();
    }, 14000);
  });
}

const main = async () => {
  console.log('[exp] pi cli exists =', fs.existsSync(PI_CLI));
  await run('A. pi 1.0.4 原样 + .ts 扩展（预期 jiti 缺失）', {});
  await run('B. 同一 pi 1.0.4 + NODE_PATH 指向含 jiti 的 node_modules', { NODE_PATH: JITI_NODE_MODULES });
  fs.writeFileSync(path.join(HERE, 'pi104_jiti_experiment.md'), OUT.join('\n\n') + '\n', 'utf-8');
  process.exit(0);
};
main();
