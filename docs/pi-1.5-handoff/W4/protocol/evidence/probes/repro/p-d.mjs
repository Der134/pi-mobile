// W4 P-D：扩展对 pi-ai 直接消费者回源（W1 隔离 npm 树只读）+ P-B 消费者判定。
// 依据 W0-F P-D：D1 telemetryContext / D2 pi-user-agent/getPiUserAgent /
// D3 resolveTranscriptTools+anchorsAdditions / D4 grammar delta/before_provider_headers/identity/device_code。
// 只读扫描 + 目标版本导出运行态探测；不改 W1 原件（使用只读副本 probes/w1）。
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { BASE, mkdirp } from './lib.mjs';

const outDir = path.join(BASE, 'probes', 'out');
mkdirp(outDir);
const w1nm = path.join(BASE, 'probes', 'w1', 'agent', 'npm', 'node_modules');
const pkgs = ['pi-web-access', '@juicesharp/rpiv-ask-user-question', '@juicesharp/rpiv-todo', 'pi-lens', 'pi-powerline-footer', 'pi-subagents'];

function walkFiles(root, out = []) {
  if (!fs.existsSync(root)) return out;
  for (const name of fs.readdirSync(root)) {
    const p = path.join(root, name);
    const st = fs.lstatSync(p);
    if (st.isDirectory()) walkFiles(p, out);
    else if (/\.(js|mjs|cjs|ts|tsx)$/.test(name) && !name.endsWith('.d.ts')) out.push(p);
  }
  return out;
}

const symbols = {
  telemetryContext: /telemetryContext/,
  piUserAgentImport: /pi-ai\/utils\/pi-user-agent|pi-ai\/.*pi-user-agent/,
  getPiUserAgent: /getPiUserAgent|formatUserAgent/,
  resolveTranscriptTools: /resolveTranscriptTools/,
  anchorsAdditions: /anchorsAdditions/,
  grammarDelta: /appendGrammarToolInputJsonDelta|closeGrammarToolInputJsonDelta/,
  beforeProviderHeaders: /before_provider_headers|beforeProviderHeaders/,
  identity: /\bidentity\b/,
  deviceCode: /device_code|deviceCode/,
  navigateTree: /navigateTree|generateBranchSummary|session_before_tree/,
};

const scan = {};
for (const pkg of pkgs) {
  const dir = path.join(w1nm, pkg);
  const files = walkFiles(dir);
  const hits = {};
  for (const [key, re] of Object.entries(symbols)) {
    const found = [];
    for (const f of files) {
      let text;
      try { text = fs.readFileSync(f, 'utf8'); } catch { continue; }
      const lines = text.split('\n');
      for (let i = 0; i < lines.length; i++) {
        if (re.test(lines[i])) {
          found.push({ file: path.relative(dir, f), line: i + 1, text: lines[i].trim().slice(0, 240) });
          if (found.length >= 6) break;
        }
      }
      if (found.length >= 6) break;
    }
    hits[key] = found;
  }
  // direct pi-ai imports
  const imports = [];
  for (const f of files) {
    let text;
    try { text = fs.readFileSync(f, 'utf8'); } catch { continue; }
    const re = /(?:from\s*|import\s*\(\s*)["'](@earendil-works\/pi-ai[^"']*)["']/g;
    let m;
    while ((m = re.exec(text))) imports.push({ file: path.relative(dir, f), spec: m[1] });
  }
  scan[pkg] = { dir: path.relative(BASE, dir), files: files.length, hits, piAiImports: [...new Map(imports.map((x) => [x.file + '|' + x.spec, x])).values()] };
}

// ── 目标 1.5.0 / 旧 1.3.0 pi-ai 运行态：相关符号是否仍导出 ──────────────
async function probeExports(root) {
  const p = path.join(root, 'node_modules', '@earendil-works', 'pi-ai', 'dist', 'index.js');
  const mod = await import(pathToFileURL(p).href);
  const keys = Object.keys(mod);
  const want = ['formatUserAgent', 'resolveTranscriptTools', 'appendGrammarToolInputJsonDelta', 'closeGrammarToolInputJsonDelta', 'identity', 'uuidv7', 'PI_AI_VERSION'];
  const out = {};
  for (const w of want) out[w] = { exported: keys.includes(w), value: keys.includes(w) ? String(mod[w]).slice(0, 120) : null };
  out.piAiVersion = mod.PI_AI_VERSION ?? null;
  return out;
}
const runtime = {
  v15: await probeExports(path.join(BASE, 'engine', 'pi-apk')),
  v13: await probeExports(path.join(BASE, 'engine130', 'pi-apk')),
};

// ── P-B：App 侧消费者（固定 pipocket HEAD 源码只读）──────────────────
const appLib = 'F:/workspace/pi-mobile/pipocket/app/lib';
const pbApp = [];
for (const name of fs.readdirSync(appLib)) {
  if (!name.endsWith('.dart')) continue;
  const text = fs.readFileSync(path.join(appLib, name), 'utf8');
  for (const re of [/\bnavigateTree\b/g, /\bgenerateBranchSummary\b/g, /\bsession_before_tree\b/g, /get_tree/g, /\bfork\b/g]) {
    const m = text.match(re);
    if (m) pbApp.push({ file: name, pattern: re.source, count: m.length });
  }
}

const result = { probe: 'P-D/P-B', w1Tree: path.relative(BASE, w1nm), packages: scan, piAiRuntimeExports: runtime, pB: { appConsumerSearch: pbApp } };
fs.writeFileSync(path.join(outDir, 'p-d.json'), JSON.stringify(result, null, 1));
console.log(JSON.stringify({
  packages: Object.fromEntries(Object.entries(scan).map(([k, v]) => [k, {
    files: v.files,
    piAiImports: v.piAiImports.length,
    hitCounts: Object.fromEntries(Object.entries(v.hits).map(([s, arr]) => [s, arr.length])),
  }])),
  runtime,
  pB: pbApp,
}, null, 1));
