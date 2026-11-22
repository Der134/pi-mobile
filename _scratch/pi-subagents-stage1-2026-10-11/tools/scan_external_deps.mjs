/**
 * 静态枚举：App 的 pi-apk/dist 里**被外部化**的裸模块（bundle 未内联的 import/require），
 * 对比本机 npm 版 pi 的依赖树，给出「缺失清单 + 体积」——用于一次性补齐 pi.tgz。
 * 用法：node scan_external_deps.mjs <pi-apk 目录> <本机 pi 包目录>
 */
import * as fs from 'node:fs';
import * as path from 'node:path';
import { builtinModules } from 'node:module';

const [, , APK_DIR, LOCAL_PI] = process.argv;
const BUILTINS = new Set([...builtinModules, ...builtinModules.map((m) => `node:${m}`)]);

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (e.name.endsWith('.js') || e.name.endsWith('.mjs')) out.push(p);
  }
  return out;
}

const files = walk(path.join(APK_DIR, 'dist'));
const specs = new Map();          // spec -> [files]
const re = /(?:from\s*|require\(\s*|import\(\s*)["']([^"']+)["']/g;
// 严格 specifier 形状：排除压缩代码里的字符串噪声
const SHAPE = /^(@[a-z0-9][\w.-]*\/)?[a-z0-9][\w.-]*(\/[\w.-]+)*$/i;
for (const f of files) {
  const txt = fs.readFileSync(f, 'utf-8');
  let m;
  while ((m = re.exec(txt)) !== null) {
    const s = m[1];
    if (s.startsWith('.') || s.startsWith('/') || s.startsWith('data:') || s.startsWith('http')) continue;
    if (BUILTINS.has(s)) continue;
    if (s.length > 64 || !SHAPE.test(s)) continue;
    if (!specs.has(s)) specs.set(s, []);
    specs.get(s).push(path.relative(APK_DIR, f));
  }
}

function pkgName(spec) {
  const parts = spec.split('/');
  return spec.startsWith('@') ? parts.slice(0, 2).join('/') : parts[0];
}

function versionOf(root, name) {
  const p = path.join(root, 'node_modules', ...name.split('/'), 'package.json');
  try { return JSON.parse(fs.readFileSync(p, 'utf-8')).version; } catch { return undefined; }
}

function dirSizeGB(dir) {
  let total = 0;
  const walkSize = (d) => {
    let ents = [];
    try { ents = fs.readdirSync(d, { withFileTypes: true }); } catch { return; }
    for (const e of ents) {
      const p = path.join(d, e.name);
      if (e.isDirectory()) walkSize(p);
      else { try { total += fs.statSync(p).size; } catch { /* ignore */ } }
    }
  };
  walkSize(dir);
  return total;
}

const apkNM = path.join(APK_DIR, 'node_modules');
const localNM = path.join(LOCAL_PI, 'node_modules');

const rows = [];
for (const [spec, users] of [...specs.entries()].sort()) {
  const name = pkgName(spec);
  const inApk = fs.existsSync(path.join(apkNM, ...name.split('/')));
  const localVer = versionOf(LOCAL_PI, name) ?? versionOf(path.dirname(LOCAL_PI), name);
  const localDir = fs.existsSync(path.join(localNM, ...name.split('/')))
    ? path.join(localNM, ...name.split('/'))
    : (fs.existsSync(path.join(path.dirname(LOCAL_PI), 'node_modules', ...name.split('/')))
      ? path.join(path.dirname(LOCAL_PI), 'node_modules', ...name.split('/')) : undefined);
  rows.push({
    spec, name, users: users.length, sample: users[0], inApk,
    localVer, sizeMB: localDir ? +(dirSizeGB(localDir) / 1048576).toFixed(2) : undefined,
  });
}

console.log('== 全部外部化裸模块（%d 个）==', rows.length);
for (const r of rows) {
  console.log('%-42s users=%-3d inApk=%-5s localVer=%-10s sizeMB=%s  e.g. %s',
    r.spec, r.users, String(r.inApk), String(r.localVer ?? '-'), String(r.sizeMB ?? '-'), r.sample);
}
const missing = rows.filter((r) => !r.inApk);
const distinct = [...new Set(missing.map((r) => r.name))];
console.log('\n== 缺失（dist 引用但 pi-apk 无）==');
for (const n of distinct) {
  const info = missing.find((r) => r.name === n);
  console.log('  %-40s 体积 %s MB  本机版本 %s', n, info.sizeMB ?? '?', info.localVer ?? '?');
}
console.log('缺失包数 = %d；合计体积 ≈ %s MB', distinct.length,
  missing.filter((r) => r.name === r.spec || r.spec === r.name).reduce((a, r) => a + (r.sizeMB ?? 0), 0).toFixed(2));
