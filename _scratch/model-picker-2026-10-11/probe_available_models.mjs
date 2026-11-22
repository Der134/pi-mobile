// 只读取证：pi 1.1.0（App 资产 pi.tgz 解出的同一份）RPC get_available_models
// 是否包含 type != "chat" 的条目（classifier/decision）？——决定 2C-C1 是否真有数据源。
// 零成本：假 key、PI_OFFLINE=1、不发起任何模型调用。
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';

const ROOT = 'F:/workspace/pi-mobile/_scratch/pi110-2026-10-11/smoke/pi-apk';
const CLI = path.join(ROOT, 'dist/bundle/cli.js');
const WORK = path.join(process.env.TEMP, 'pipocket-model-probe', 'run');
fs.rmSync(WORK, { recursive: true, force: true });
const HOME = path.join(WORK, 'pihome');
const CWD = path.join(WORK, 'workspace');
fs.mkdirSync(HOME, { recursive: true });
fs.mkdirSync(CWD, { recursive: true });

// 假 key：仅用于「已配置供应商」判定（AGENTS.md §5.4：不进对话/日志）
const FAKE = { type: 'api_key', key: 'sk-fake-probe-000' };
const providers = ['openai', 'typesafe', 'cloudflare-workers-ai', 'openrouter', 'anthropic'];
const auth = {};
for (const p of providers) auth[p] = FAKE;
fs.writeFileSync(path.join(HOME, 'auth.json'), JSON.stringify(auth, null, 2));
fs.writeFileSync(path.join(HOME, 'models.json'), JSON.stringify({ providers: {} }, null, 2));

const child = spawn(process.execPath, [CLI, '--mode', 'rpc'], {
  cwd: CWD,
  env: { ...process.env, PI_CODING_AGENT_DIR: HOME, PI_OFFLINE: '1' },
  stdio: ['pipe', 'pipe', 'pipe'],
});
let out = '', err = '';
child.stdout.on('data', (d) => { out += d.toString(); });
child.stderr.on('data', (d) => { err += d.toString(); });
child.stdin.write(JSON.stringify({ type: 'get_available_models', id: 'm1' }) + '\n');

const started = Date.now();
while (!out.includes('"id":"m1"') && Date.now() - started < 30000) {
  await new Promise((r) => setTimeout(r, 300));
}
child.kill('SIGKILL');
await new Promise((r) => setTimeout(r, 300));

const frames = out.split(/\r?\n/).filter(Boolean)
  .map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
const resp = frames.find((f) => f.id === 'm1');
const models = (resp?.data?.models) ?? [];
const hist = {};
for (const m of models) {
  const t = m.type ?? '(missing)';
  hist[t] = (hist[t] ?? 0) + 1;
}
console.log('frames =', frames.length, 'types =', [...new Set(frames.map((f) => f.type))].join(','));
console.log('get_available_models success =', resp?.success, 'count =', models.length);
console.log('type histogram =', JSON.stringify(hist));
console.log('non-chat entries =', JSON.stringify(
  models.filter((m) => (m.type ?? 'chat') !== 'chat')
    .map((m) => ({ provider: m.provider, id: m.id, type: m.type })).slice(0, 20)));
console.log('sample ids =', JSON.stringify(models.slice(0, 8).map((m) => `${m.provider}/${m.id}${m.type ? '[' + m.type + ']' : ''}`)));
console.log('has claude-haiku-5-5 =', models.some((m) => m.id === 'claude-haiku-5-5'));
console.log('has gpt-6-luna =', models.some((m) => m.id === 'gpt-6-luna'));
console.log('stderr head =', JSON.stringify(err.slice(0, 300)));
fs.writeFileSync(new URL('./probe-out.json', import.meta.url),
  JSON.stringify({ count: models.length, hist, models }, null, 2));
