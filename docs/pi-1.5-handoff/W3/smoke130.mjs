// pi 1.3.0 资产冒烟：tgz 解压 → --version → RPC get_state/get_session_stats/get_available_models → mcp list --json
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync, execFileSync } from 'node:child_process';

const ROOT = 'C:/Users/12648/AppData/Local/Temp/pi-w3-150-6fa_ohbn';
const TGZ = path.join(ROOT, 'pi.tgz');
const WORK = path.join(ROOT, 'smoke');
fs.rmSync(WORK, { recursive: true, force: true });
fs.mkdirSync(WORK, { recursive: true });
execFileSync('tar', ['--force-local', '-xzf', TGZ.replace(/\\/g, '/'), '-C', WORK.replace(/\\/g, '/')], { stdio: 'inherit' });

const CLI = path.join(WORK, 'pi-apk/dist/bundle/cli.js');
const HOME = path.join(WORK, 'pihome');
const CWD = path.join(WORK, 'workspace');
fs.mkdirSync(HOME, { recursive: true });
fs.mkdirSync(CWD, { recursive: true });
const env = { ...process.env, PI_CODING_AGENT_DIR: HOME };

const v = spawnSync(process.execPath, [CLI, '--version'], { encoding: 'utf8', env });
console.log('--version rc =', v.status, 'out =', JSON.stringify((v.stdout || '').trim()), 'err =', JSON.stringify((v.stderr || '').trim().slice(0, 300)));

const child = spawn(process.execPath, [CLI, '--mode', 'rpc'], { cwd: CWD, env, stdio: ['pipe', 'pipe', 'pipe'] });
let out = '', err = '';
child.stdout.on('data', (d) => { out += d.toString(); });
child.stderr.on('data', (d) => { err += d.toString(); });
const ids = ['1', '2', '3'];
for (const [i, type] of ['get_state', 'get_session_stats', 'get_available_models'].entries()) {
  child.stdin.write(JSON.stringify({ type, id: ids[i] }) + '\n');
}

const started = Date.now();
await new Promise((resolve) => {
  const t = setInterval(() => {
    const doneIds = ids.every((id) => out.includes(`"id":"${id}"`));
    if (doneIds || Date.now() - started > 30000) { clearInterval(t); resolve(); }
  }, 300);
});
await new Promise((r) => setTimeout(r, 500));
child.kill('SIGKILL');

const frames = out.split(/\r?\n/).filter(Boolean).map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
const byId = Object.fromEntries(frames.filter((f) => f.id).map((f) => [f.id, f]));
const summarize = (f) => f ? JSON.stringify(f).slice(0, 500) : 'MISSING';
console.log('rpc frames =', frames.length, 'types =', [...new Set(frames.map((f) => f.type))].join(','));
console.log('get_state =', summarize(byId['1']));
console.log('get_session_stats =', summarize(byId['2']));
console.log('get_available_models =', summarize(byId['3']));
console.log('stderr missing-module =', /Cannot find module|ERR_MODULE_NOT_FOUND/.test(err), JSON.stringify(err.slice(0, 500)));

const mcp = spawnSync(process.execPath, [CLI, 'mcp', 'list', '--json'], { encoding: 'utf8', env, cwd: CWD });
const mcpLast = (mcp.stdout || '').trim().split(/\r?\n/).filter(Boolean).slice(-1)[0] || '';
console.log('mcp list rc =', mcp.status, 'last =', mcpLast.slice(0, 300), 'err =', JSON.stringify((mcp.stderr || '').trim().slice(0, 300)));

fs.writeFileSync(path.join(ROOT, 'smoke.txt'), [
  `version_rc=${v.status}`,
  `version_out=${(v.stdout || '').trim()}`,
  `rpc_types=${[...new Set(frames.map((f) => f.type))].join(',')}`,
  `rpc_frames=${frames.length}`,
  `get_state=${byId['1'] ? 'YES' : 'NO'}`,
  `get_session_stats=${byId['2'] ? 'YES' : 'NO'}`,
  `get_available_models=${byId['3'] ? 'YES' : 'NO'}`,
  `stderr_rpc=${err.trim()}`,
  `mcp_rc=${mcp.status}`,
  `mcp_last=${mcpLast}`,
].join('\n') + '\n');
