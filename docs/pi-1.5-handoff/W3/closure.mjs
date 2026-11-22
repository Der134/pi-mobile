// A1 运行时闭包清单：扫描 pi 1.1.0 dist 的裸模块 import，结合 npm 安装树算传递闭包。
// 用法：node closure.mjs <outDir>
import fs from 'node:fs';
import path from 'node:path';
import { builtinModules } from 'node:module';

const PKG_DIR = 'C:/Users/12648/AppData/Local/Temp/pi-w3-150-6fa_ohbn/clean/node_modules/@earendil-works/pi-coding-agent';
const DIST = path.join(PKG_DIR, 'dist');
const TREE = 'C:/Users/12648/AppData/Local/Temp/pi-w3-150-6fa_ohbn/clean/tree-paths.txt';
const OUT = process.argv[2] || 'C:/Users/12648/AppData/Local/Temp/pi-w3-150-6fa_ohbn';
fs.mkdirSync(OUT, { recursive: true });

const BUILTINS = new Set([...builtinModules, ...builtinModules.map((m) => `node:${m}`)]);

// ---------- 安装树：name -> 目录（取最浅的一个） ----------
const treePaths = fs.readFileSync(TREE, 'utf8').split(/\r?\n/).map((s) => s.trim()).filter(Boolean);
const byName = new Map();
for (const dir of treePaths) {
  const pj = path.join(dir, 'package.json');
  if (!fs.existsSync(pj)) continue;
  let j;
  try { j = JSON.parse(fs.readFileSync(pj, 'utf8')); } catch { continue; }
  if (!j.name) continue;
  const prev = byName.get(j.name);
  if (!prev || dir.split(/[\\/]/).length < prev.dir.split(/[\\/]/).length) {
    byName.set(j.name, { dir, version: j.version });
  }
}
console.log(`installed dirs=${treePaths.length} distinct names=${byName.size}`);

// ---------- 扫描 dist 裸 import ----------
function* walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) yield* walk(p);
    else if (e.isFile() && /\.(js|mjs|cjs)$/.test(e.name)) yield p;
  }
}
const pkgOf = (spec) => {
  if (spec.startsWith('@')) return spec.split('/').slice(0, 2).join('/');
  return spec.split('/')[0];
};
const RE = /(?:from\s*|import\s*\(\s*|require\s*\(\s*|export\s+[^;]*?from\s*)['"]([^'"]+)['"]/g;
const roots = new Map();      // pkg -> [{file,line,spec}]
let files = 0;
for (const f of walk(DIST)) {
  files++;
  const lines = fs.readFileSync(f, 'utf8').split(/\r?\n/);
  lines.forEach((line, i) => {
    let m;
    RE.lastIndex = 0;
    while ((m = RE.exec(line))) {
      const spec = m[1];
      if (!spec || spec.startsWith('.') || spec.startsWith('/')) continue;
      const name = pkgOf(spec);
      if (BUILTINS.has(spec) || BUILTINS.has(name)) continue;
      if (!byName.has(name)) continue; // 已安装树里没有 ⇒ 真 bundler 内联或 optional
      const arr = roots.get(name) || [];
      if (arr.length < 3) arr.push({ file: f.replace(/\\/g, '/').replace(PKG_DIR.replace(/\\/g, '/'), '<pi>'), line: i + 1, spec });
      roots.set(name, arr);
    }
  });
}
console.log(`dist js files=${files} root packages=${roots.size}`);

// ---------- 传递闭包 ----------
const DEP_KEYS = ['dependencies', 'optionalDependencies'];
const closure = new Map();
const queue = [...roots.keys()];
while (queue.length) {
  const name = queue.shift();
  if (closure.has(name)) continue;
  const node = byName.get(name);
  if (!node) { closure.set(name, { missing: true }); continue; }
  const j = JSON.parse(fs.readFileSync(path.join(node.dir, 'package.json'), 'utf8'));
  closure.set(name, { version: j.version, dir: node.dir });
  for (const k of DEP_KEYS) {
    for (const dep of Object.keys(j[k] || {})) {
      if (!closure.has(dep) && !queue.includes(dep)) queue.push(dep);
    }
  }
}

// ---------- 体积 ----------
function sizeOf(dir) {
  let total = 0; const stack = [dir];
  while (stack.length) {
    const cur = stack.pop();
    let ents; try { ents = fs.readdirSync(cur, { withFileTypes: true }); } catch { continue; }
    for (const e of ents) {
      const p = path.join(cur, e.name);
      if (e.isDirectory()) stack.push(p);
      else if (e.isFile()) { try { total += fs.statSync(p).size; } catch {} }
    }
  }
  return total;
}
const rows = [];
for (const [name, info] of closure) {
  const sz = info.missing ? 0 : sizeOf(info.dir);
  rows.push({ name, version: info.version || '?', mb: +(sz / 1048576).toFixed(2), missing: !!info.missing });
}
rows.sort((a, b) => b.mb - a.mb);

// ---------- 报告 ----------
const report = {
  generatedAt: new Date().toISOString(),
  pi: JSON.parse(fs.readFileSync(path.join(PKG_DIR, 'package.json'), 'utf8')).version,
  distFiles: files,
  roots: Object.fromEntries([...roots].map(([k, v]) => [k, v])),
  closure: rows,
  totalMb: +rows.reduce((s, r) => s + r.mb, 0).toFixed(1),
};
fs.writeFileSync(path.join(OUT, 'closure.json'), JSON.stringify(report, null, 2));
const lines = [];
lines.push(`# pi ${report.pi} 运行期闭包（dist 静态扫描 + 安装树传递）`);
lines.push(`dist js=${files}  root pkgs=${roots.size}  closure pkgs=${rows.length}  raw=${report.totalMb} MB`);
lines.push('');
lines.push('## roots（dist 直接 import，带 file:line 证据）');
for (const [name, ev] of [...roots].sort()) {
  lines.push(`- ${name}`);
  for (const e of ev) lines.push(`    ${e.file}:${e.line}  (${e.spec})`);
}
lines.push('');
lines.push('## closure（按体积倒序）');
for (const r of rows) lines.push(`- ${r.name}@${r.version}  ${r.mb} MB${r.missing ? '  [MISSING]' : ''}`);
fs.writeFileSync(path.join(OUT, 'closure.txt'), lines.join('\n') + '\n');
console.log(`closure pkgs=${rows.length} raw=${report.totalMb} MB -> ${OUT}/closure.txt`);
