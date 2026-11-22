/**
 * 静态导入图：从指定入口出发，跟随相对导入 + 裸模块，算出「运行期真正会加载的包闭包」。
 * 用法：node dep_closure.mjs <pi-apk 目录> <npm 安装的完整闭包 node_modules> [入口...]
 */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { builtinModules } from 'node:module';

const [, , APK_DIR, FULL_NM, ...ENTRIES] = process.argv;
const BUILTINS = new Set([...builtinModules, ...builtinModules.map((m) => `node:${m}`)]);
const DIST = path.join(APK_DIR, 'dist');

const REL_RE = /(?:from\s*|require\(\s*|import\(\s*)["'](\.[^"']+)["']/g;
const BARE_RE = /(?:from\s*|require\(\s*|import\(\s*)["']([^."'][^"']*)["']/g;

function pkgOf(spec) {
  const clean = spec.replace(/^node:/, '');
  if (BUILTINS.has(clean)) return null;
  const parts = clean.split('/');
  return clean.startsWith('@') ? parts.slice(0, 2).join('/') : parts[0];
}

function resolveRel(fromFile, spec) {
  const base = path.resolve(path.dirname(fromFile), spec);
  const cands = [base, base + '.js', base + '.mjs', base + '.cjs',
    path.join(base, 'index.js'), path.join(base, 'index.mjs')];
  for (const c of cands) { try { if (fs.statSync(c).isFile()) return c; } catch { /* next */ } }
  return undefined;
}

const visited = new Set();
const packages = new Map();     // pkg -> sample importer
const queue = ENTRIES.map((e) => path.join(DIST, e));

while (queue.length) {
  const f = queue.pop();
  if (!f || visited.has(f)) continue;
  visited.add(f);
  let txt;
  try { txt = fs.readFileSync(f, 'utf-8'); } catch { continue; }
  let m;
  REL_RE.lastIndex = 0;
  while ((m = REL_RE.exec(txt)) !== null) {
    const r = resolveRel(f, m[1]);
    if (r) queue.push(r);
  }
  BARE_RE.lastIndex = 0;
  while ((m = BARE_RE.exec(txt)) !== null) {
    const p = pkgOf(m[1]);
    if (p && !packages.has(p)) packages.set(p, path.relative(APK_DIR, f));
  }
}

function dirSizeMB(dir) {
  let total = 0;
  const walk = (d) => {
    let ents = [];
    try { ents = fs.readdirSync(d, { withFileTypes: true }); } catch { return; }
    for (const e of ents) {
      const p = path.join(d, e.name);
      if (e.isDirectory()) walk(p);
      else { try { total += fs.statSync(p).size; } catch { /* ignore */ } }
    }
  };
  walk(dir);
  return total / 1048576;
}

// 包闭包：包自身的依赖也要（从 npm 安装树里递归读 package.json 的 dependencies）
function depsOf(rootNm, name) {
  const pj = path.join(rootNm, ...name.split('/'), 'package.json');
  try {
    const j = JSON.parse(fs.readFileSync(pj, 'utf-8'));
    return Object.keys(j.dependencies ?? {});
  } catch { return []; }
}

const need = new Set();
const stack = [...packages.keys()];
while (stack.length) {
  const n = stack.pop();
  if (need.has(n)) continue;
  need.add(n);
  for (const d of depsOf(FULL_NM, n)) stack.push(d);
}

const apkNM = path.join(APK_DIR, 'node_modules');
let total = 0;
const rows = [];
for (const n of [...need].sort()) {
  const dir = path.join(FULL_NM, ...n.split('/'));
  const mb = fs.existsSync(dir) ? dirSizeMB(dir) : 0;
  const inApk = fs.existsSync(path.join(apkNM, ...n.split('/')));
  total += mb;
  rows.push({ n, mb: +mb.toFixed(2), inApk, importer: packages.get(n) ?? '(transitive)' });
}
console.log('入口 = %s', ENTRIES.join(', '));
console.log('扫描到的 dist 文件数 = %d；直接裸模块 = %d；含传递依赖的包闭包 = %d',
  visited.size, packages.size, need.size);
for (const r of rows) {
  console.log('  %-44s %7s MB  inApk=%-5s  %s', r.n, r.mb, String(r.inApk), r.importer);
}
console.log('\n合计体积（含传递依赖，去重后按包目录）≈ %s MB', total.toFixed(1));
