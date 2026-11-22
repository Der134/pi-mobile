// W4 P-C：MCP 配置面（stdio 连接、BOM、非法 URL、项目未信任忽略）。
// D23 写入例外属 App 侧纯逻辑，由既有 mcp_config_test（本轮 60/60 逻辑测试内）覆盖；
// 本探针只验证引擎实际解析/连接行为。无网络、无模型。
import fs from 'node:fs';
import path from 'node:path';
import { BASE, startEngine, finish, mkdirp } from './lib.mjs';

const root = path.join(BASE, 'probes', 'p-c');
mkdirp(root);
const serverPath = path.join(root, 'server-copy.mjs');
fs.copyFileSync(path.join(BASE, 'probes', 'p-c', 'server.mjs'), serverPath);
const result = { probe: 'P-C', cases: [], errors: [] };
const stamp = Date.now();
const mkMarker = (name) => path.join(root, name + '-' + stamp + '.marker.jsonl');
const mcpConfig = (marker, name) => ({ mcpServers: { [name]: { command: process.execPath, args: [serverPath], env: { W4_MARKER: marker } } } });

function readMarker(p) {
  if (!fs.existsSync(p)) return [];
  return fs.readFileSync(p, 'utf8').split('\n').filter(Boolean).map((l) => { try { return JSON.parse(l); } catch { return { bad: l }; } });
}
async function waitFor(pred, ms = 60000) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    if (pred()) return true;
    await new Promise((r) => setTimeout(r, 200));
  }
  return false;
}

// ── Case 1：正常 stdio 连接（普通 JSON）────────────────────────────────
{
  const agent = path.join(root, 'agent1');
  mkdirp(agent);
  const marker = mkMarker('c1');
  fs.writeFileSync(path.join(agent, 'mcp.json'), JSON.stringify(mcpConfig(marker, 'w4probe'), null, 1));
  const e = startEngine({ tag: 'pc1', agent, home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  const st = await e.request({ type: 'get_state' }, 180000);
  const got = await waitFor(() => readMarker(marker).some((x) => x.method === 'initialize'), 30000);
  await finish(e, path.join(root, 'case1.json'));
  result.cases.push({ case: 'stdio-connect', startSuccess: st.success === true, initializeSeen: got,
    methods: readMarker(marker).map((x) => x.method) });
}

// ── Case 2：全局 mcp.json 带 BOM ──────────────────────────────────────
{
  const agent = path.join(root, 'agent2');
  mkdirp(agent);
  const marker = mkMarker('c2');
  const text = JSON.stringify(mcpConfig(marker, 'w4probe-bom'), null, 1);
  fs.writeFileSync(path.join(agent, 'mcp.json'), Buffer.concat([Buffer.from([0xef, 0xbb, 0xbf]), Buffer.from(text)]));
  const e = startEngine({ tag: 'pc2', agent, home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  const st = await e.request({ type: 'get_state' }, 180000);
  const got = await waitFor(() => readMarker(marker).some((x) => x.method === 'initialize'), 30000);
  await finish(e, path.join(root, 'case2.json'));
  result.cases.push({ case: 'bom-mcp-json', startSuccess: st.success === true, initializeSeen: got,
    methods: readMarker(marker).map((x) => x.method) });
}

// ── Case 3：非法 URL 配置（file:）应被拒；无法观测错误文本时记录 UNKNOWN 边界 ──
{
  const agent = path.join(root, 'agent3');
  mkdirp(agent);
  const marker = mkMarker('c3');
  fs.writeFileSync(path.join(agent, 'mcp.json'), JSON.stringify({
    mcpServers: {
      evil: { url: 'file:///c:/windows/win.ini', type: 'http' },
      w4probe: { command: process.execPath, args: [serverPath], env: { W4_MARKER: marker } },
    },
  }, null, 1));
  const e = startEngine({ tag: 'pc3', agent, home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  const st = await e.request({ type: 'get_state' }, 180000);
  const got = await waitFor(() => readMarker(marker).some((x) => x.method === 'initialize'), 30000);
  const fin = await finish(e, path.join(root, 'case3.json'));
  result.cases.push({ case: 'invalid-file-url', startSuccess: st.success === true,
    validServerStillStarts: got, stderrLines: fin.stderrLines,
    note: '引擎启动未崩溃；evil 的拒绝文本见 case3.json stderr（若为空则错误仅内部记录 = 观测边界）' });
}

// ── Case 4：项目 .pi/mcp.json 未信任时忽略 ────────────────────────────
{
  const agent = path.join(root, 'agent4');
  const cwd = path.join(root, 'cwd4');
  mkdirp(agent); mkdirp(path.join(cwd, '.pi'));
  const marker = mkMarker('c4');
  fs.writeFileSync(path.join(agent, 'mcp.json'), '{"mcpServers":{}}');
  fs.writeFileSync(path.join(cwd, '.pi', 'mcp.json'), JSON.stringify(mcpConfig(marker, 'project-server'), null, 1));
  const e = startEngine({ tag: 'pc4', agent, home: path.join(root, 'home'), cwd });
  const st = await e.request({ type: 'get_state' }, 180000);
  await e.sleep(3000);
  await finish(e, path.join(root, 'case4.json'));
  result.cases.push({ case: 'untrusted-project-mcp', startSuccess: st.success === true,
    projectServerStarted: readMarker(marker).some((x) => x.method === 'initialize'),
    note: '无 trust 时项目 mcp.json 应被忽略（引擎 docs/mcp.md + config.js:108-109）' });
}

fs.writeFileSync(path.join(BASE, 'probes', 'out', 'p-c.json'), JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));
