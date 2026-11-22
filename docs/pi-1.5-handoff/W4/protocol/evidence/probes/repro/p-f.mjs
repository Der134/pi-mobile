// W4 P-F：配置面实测（全局/项目 settings、BOM、未知字段保留、离线 -e/缺包）。
// 全部在系统临时目录的隔离配置里；不改用户 ~/.pi。无模型、无网络（--offline）。
import fs from 'node:fs';
import path from 'node:path';
import { BASE, startEngine, finish, mkdirp } from './lib.mjs';

const root = path.join(BASE, 'probes', 'p-f');
mkdirp(root);
const out = (name) => path.join(root, name);
const result = { probe: 'P-F', cases: [], errors: [] };

// ── Case 1：全局 settings 带 BOM + 未知字段；改一项后复读是否保留 ──────────
{
  const agent = out('agent1');
  const home = out('home1');
  const cwd = out('cwd1');
  mkdirp(agent); mkdirp(cwd);
  const bom = Buffer.from([0xef, 0xbb, 0xbf]);
  const settings = {
    thinkingLevel: 'off',
    unknownKey: { keep: true, nested: [1, 2, 3] },
    defaultProvider: 'w4-nonexistent-provider',
    defaultModel: 'w4-nonexistent-model',
  };
  fs.writeFileSync(path.join(agent, 'settings.json'), Buffer.concat([bom, Buffer.from(JSON.stringify(settings, null, 1))]));
  const before = fs.readFileSync(path.join(agent, 'settings.json'));
  const e = startEngine({ tag: 'pf1', agent, home, cwd });
  const st = await e.request({ type: 'get_state' }, 180000);
  const setThink = await e.request({ type: 'set_thinking_level', level: 'high' }, 30000);
  const st2 = await e.request({ type: 'get_state' }, 30000);
  await finish(e, out('case1.json'));
  const after = fs.readFileSync(path.join(agent, 'settings.json'));
  let parsed = null;
  try { parsed = JSON.parse(after.toString('utf8').replace(/^\uFEFF/, '')); } catch { parsed = null; }
  result.cases.push({
    case: 'global-settings-bom-unknown-fields',
    startSuccess: st.success === true,
    setThinkingLevel: { success: setThink.success, level: st2.data?.thinkingLevel ?? null },
    bomPreserved: after[0] === 0xef && after[1] === 0xbb && after[2] === 0xbf,
    bytesBefore: before.length, bytesAfter: after.length,
    unknownKeyRetained: parsed ? JSON.stringify(parsed.unknownKey) === JSON.stringify(settings.unknownKey) : null,
    defaultProviderRetained: parsed?.defaultProvider ?? null,
    defaultModelRetained: parsed?.defaultModel ?? null,
  });
}

// ── Case 2：项目级 .pi/settings.json 未信任时是否被忽略 ────────────────────
{
  const agent = out('agent2');
  const cwd = out('cwd2');
  mkdirp(agent);
  mkdirp(path.join(cwd, '.pi'));
  fs.writeFileSync(path.join(agent, 'settings.json'), JSON.stringify({ thinkingLevel: 'off' }));
  fs.writeFileSync(path.join(cwd, '.pi', 'settings.json'),
    JSON.stringify({ thinkingLevel: 'high', defaultModel: 'project-only-model' }));
  const e = startEngine({ tag: 'pf2', agent, home: out('home2'), cwd });
  const st = await e.request({ type: 'get_state' }, 180000);
  const stData = st.success === true ? st.data : null;
  await finish(e, out('case2.json'));
  result.cases.push({
    case: 'untrusted-project-settings',
    startSuccess: st.success === true,
    thinkingLevel: stData?.thinkingLevel ?? null,
    model: stData?.model?.name ?? stData?.model ?? null,
    note: '无 trust.json；项目 settings 不应生效（实际值见左）',
  });
}

// ── Case 3：缺包启动（settings.packages 指向不存在的 npm 包，离线）────────
{
  const agent = out('agent3');
  mkdirp(agent);
  fs.writeFileSync(path.join(agent, 'settings.json'),
    JSON.stringify({ packages: ['npm:w4-no-such-pkg-xyz@0.0.1'] }));
  const e = startEngine({ tag: 'pf3', agent, home: out('home3'), cwd: out('cwd3') });
  const st = await e.request({ type: 'get_state' }, 180000);
  const cmd = await e.request({ type: 'get_commands' }, 30000);
  const fin = await finish(e, out('case3.json'));
  result.cases.push({
    case: 'missing-package-startup-offline',
    startSuccess: st.success === true,
    getCommandsSuccess: cmd.success === true,
    commandCount: cmd.data?.commands?.length ?? null,
    stderr: fin.stderrLines,
    note: '启动未因缺包崩溃；警告文本见 case3.json stderr（未联网、未自动安装）',
  });
}

// ── Case 4：显式 install 缺包（--offline，必须失败且不联网）───────────────
{
  const agent = out('agent4');
  mkdirp(agent);
  mkdirp(out('cwd4'));
  fs.writeFileSync(path.join(agent, 'settings.json'), '{}');
  const { spawnSync } = await import('node:child_process');
  const cli = path.join(BASE, 'engine', 'pi-apk', 'dist', 'cli.js');
  const env = { ...process.env, PI_CODING_AGENT_DIR: agent, HOME: out('home4'), USERPROFILE: out('home4') };
  for (const k of Object.keys(env)) if (/API_KEY|TOKEN|SECRET|CREDENTIAL/i.test(k)) delete env[k];
  const r = spawnSync(process.execPath, [cli, 'install', 'npm:w4-no-such-pkg-xyz@0.0.1', '--offline'], {
    cwd: out('cwd4'), env, encoding: 'utf8', timeout: 90000,
  });
  result.cases.push({
    case: 'explicit-install-missing-pkg-offline',
    exit: r.status, signal: r.signal,
    stdoutTail: (r.stdout ?? '').split('\n').filter(Boolean).slice(-4),
    stderrTail: (r.stderr ?? '').split('\n').filter(Boolean).slice(-4),
  });
}

fs.writeFileSync(path.join(BASE, 'probes', 'out', 'p-f.json'), JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));
