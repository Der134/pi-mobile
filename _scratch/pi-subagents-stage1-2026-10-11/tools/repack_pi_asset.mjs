/**
 * 确定性重打包：把「dist 代码引用但资产缺失」的运行期依赖（含传递依赖）补进 pi-apk/node_modules，
 * 重新打出 pi.tgz。为便于复用，脚本自带本地零成本验证：
 *   ① 逐个 import 关键入口（dist/index.js、dist/cli/args.js、dist/main.js…）——缺模块会立即报错；
 *   ② 打印新旧尺寸与新增包清单。
 * 用法：node repack_pi_asset.mjs <repo pi.tgz> <npm 完整闭包 node_modules> <stage 目录> <输出 tgz>
 */
import { execFileSync } from 'node:child_process';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { builtinModules } from 'node:module';

const [, , SRC_TGZ, FULL_NM, STAGE, OUT_TGZ] = process.argv;
const BUILTINS = new Set([...builtinModules, ...builtinModules.map((m) => `node:${m}`)]);
const SHAPE = /^(@[a-z0-9][\w.-]*\/)?[a-z0-9][\w.-]*(\/[\w.-]+)*$/i;
const SKIP = new Set([
  '@aws-sdk/signature-v4-crt', '@aws-sdk/signature-v4a', 'bufferutil', 'kerberos',
  'utf-8-validate', 'apiKey', 'pi-telemetry', '@types/node',
]);

fs.rmSync(STAGE, { recursive: true, force: true });
fs.mkdirSync(STAGE, { recursive: true });
execFileSync('tar', ['-xzf', SRC_TGZ, '-C', STAGE], { stdio: 'inherit' });
const APK = path.join(STAGE, 'pi-apk');
console.log('[repack] 解包 OK：', APK);

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (/\.(js|mjs|cjs)$/.test(e.name)) out.push(p);
  }
  return out;
}

function pkgOf(spec) {
  const s = spec.replace(/^node:/, '');
  if (BUILTINS.has(s)) return null;
  const parts = s.split('/');
  return s.startsWith('@') ? parts.slice(0, 2).join('/') : parts[0];
}

// ① 收集 dist 代码引用的裸模块
const referenced = new Set();
const re = /(?:from\s*|require\(\s*|import\(\s*)["']([^"']+)["']/g;
for (const f of walk(path.join(APK, 'dist'))) {
  const txt = fs.readFileSync(f, 'utf-8');
  let m;
  while ((m = re.exec(txt)) !== null) {
    const s = m[1];
    if (s.startsWith('.') || s.startsWith('/') || s.startsWith('data:') || s.startsWith('http')) continue;
    if (s.length > 64 || !SHAPE.test(s)) continue;
    const p = pkgOf(s);
    if (p && !SKIP.has(p)) referenced.add(p);
  }
}

// ② 传递依赖闭包（按 npm 闭包里的 package.json）
function depsOf(name) {
  try {
    const j = JSON.parse(fs.readFileSync(path.join(FULL_NM, ...name.split('/'), 'package.json'), 'utf-8'));
    return Object.keys(j.dependencies ?? {});
  } catch { return []; }
}

const need = new Set();
const stack = [...referenced];
while (stack.length) {
  const n = stack.pop();
  if (need.has(n) || SKIP.has(n)) continue;
  need.add(n);
  for (const d of depsOf(n)) stack.push(d);
}

// ③ 只补缺失项（资产里已有的不动）
const apkNM = path.join(APK, 'node_modules');
const added = [];
let bytes = 0;
for (const n of [...need].sort()) {
  const dst = path.join(apkNM, ...n.split('/'));
  if (fs.existsSync(dst)) continue;
  const src = path.join(FULL_NM, ...n.split('/'));
  if (!fs.existsSync(src)) { console.log('[repack] 源缺失，跳过：', n); continue; }
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  fs.cpSync(src, dst, { recursive: true, dereference: true });
  const size = execFileSync('du', ['-sb', dst], { encoding: 'utf-8' }).split('\t')[0];
  bytes += Number(size);
  added.push(`${n} (${(Number(size) / 1048576).toFixed(2)} MB)`);
}
console.log('[repack] 新增包 %d 个，合计 %s MB', added.length, (bytes / 1048576).toFixed(2));
for (const a of added) console.log('   +', a);

// ④ 本地零成本验证：import 关键入口（缺模块会在这里炸）
const entries = ['dist/index.js', 'dist/cli/args.js', 'dist/main.js', 'dist/config.js',
  'dist/core/agent-session.js', 'dist/core/extensions/jiti-loader.js'];
let fails = 0;
for (const rel of entries) {
  const p = path.join(APK, rel);
  if (!fs.existsSync(p)) { console.log('[verify] 跳过（不存在）', rel); continue; }
  try {
    execFileSync(process.execPath, ['--input-type=module', '-e',
      `await import(${JSON.stringify('file:///' + p.replace(/\\/g, '/'))})`],
    { encoding: 'utf-8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 120000 });
    console.log('[verify] OK   ', rel);
  } catch (e) {
    fails++;
    const msg = (e.stderr || e.stdout || e.message || '').toString().split('\n').slice(0, 3).join(' | ');
    console.log('[verify] FAIL ', rel, '→', msg.slice(0, 300));
  }
}

// ⑤ 重打 tgz
execFileSync('tar', ['-czf', OUT_TGZ, '-C', STAGE, 'pi-apk'], { stdio: 'inherit' });
const a = fs.statSync(SRC_TGZ).size;
const b = fs.statSync(OUT_TGZ).size;
console.log('[repack] tgz: %s MB → %s MB；验证失败入口数 = %d',
  (a / 1048576).toFixed(2), (b / 1048576).toFixed(2), fails);
