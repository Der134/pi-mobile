// A3 本地冒烟：解压新资产 → node 直跑 cli.js --version + --mode rpc get_state
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { execFileSync } from 'node:child_process';

const ROOT = 'F:/workspace/pi-mobile/_scratch/pi110-2026-10-11';
const TGZ = 'F:/workspace/pi-mobile/pipocket/app/assets/engine/pi.tgz';
const WORK = path.join(ROOT, 'smoke');
fs.rmSync(WORK, { recursive: true, force: true });
fs.mkdirSync(WORK, { recursive: true });

// 1) 解压（用 bsdtar，和 App 解压同一种 .tgz）
execFileSync('tar', ['-xzf', TGZ, '-C', WORK], { stdio: 'inherit' });
const CLI = path.join(WORK, 'pi-apk/dist/bundle/cli.js');
const HOME = path.join(WORK, 'pihome');
const CWD = path.join(WORK, 'workspace');
fs.mkdirSync(HOME, { recursive: true });
fs.mkdirSync(CWD, { recursive: true });
console.log('cli exists =', fs.existsSync(CLI));

// 2) --version
const v = spawnSync(process.execPath, [CLI, '--version'], { encoding: 'utf8', env: { ...process.env, PI_CODING_AGENT_DIR: HOME } });
console.log('--version rc =', v.status, 'stdout =', JSON.stringify((v.stdout || '').trim()), 'stderr =', JSON.stringify((v.stderr || '').trim().slice(0, 300)));

// 3) --mode rpc + get_state
const child = spawn(process.execPath, [CLI, '--mode', 'rpc'], {
  cwd: CWD,
  env: { ...process.env, PI_CODING_AGENT_DIR: HOME },
  stdio: ['pipe', 'pipe', 'pipe'],
});
let out = '', err = '';
child.stdout.on('data', (d) => { out += d.toString(); });
child.stderr.on('data', (d) => { err += d.toString(); });
child.stdin.write(JSON.stringify({ type: 'get_state', id: '1' }) + '\n');

const started = Date.now();
const done = new Promise((resolve) => {
  const t = setInterval(() => {
    if (out.includes('"id":"1"') || Date.now() - started > 30000) { clearInterval(t); resolve(); }
  }, 300);
});
await done;
await new Promise((r) => setTimeout(r, 500));
child.kill('SIGKILL');

const lines = out.split(/\r?\n/).filter(Boolean);
const resp = lines.map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
console.log('rpc frames =', resp.length, 'types =', [...new Set(resp.map((r) => r.type))].join(','));
const got = resp.find((r) => r.id === '1');
console.log('get_state response =', got ? 'YES' : 'NO', got ? JSON.stringify(got).slice(0, 400) : '');
console.log('stderr missing-module =', /Cannot find module|ERR_MODULE_NOT_FOUND/.test(err), JSON.stringify(err.slice(0, 400)));
fs.writeFileSync(path.join(ROOT, 'smoke.txt'),
  [`version_rc=${v.status}`, `version_out=${(v.stdout || '').trim()}`, `stderr_version=${(v.stderr || '').trim()}`,
   `rpc_types=${[...new Set(resp.map((r) => r.type))].join(',')}`, `rpc_frames=${resp.length}`,
   `got_state=${got ? 'YES' : 'NO'}`, `stderr_rpc=${err.trim()}`].join('\n') + '\n');
