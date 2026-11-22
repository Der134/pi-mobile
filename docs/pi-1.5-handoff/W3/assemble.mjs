// A2 装配 pi 1.1.0 资产：pi-apk/ = pi 包本体 + 运行期依赖闭包（保留嵌套结构，剔构建期/类型/非运行期文件）
// 用法：node assemble.mjs
import fs from 'node:fs';
import path from 'node:path';

const SRC = 'C:/Users/12648/AppData/Local/Temp/pi-w3-150-6fa_ohbn/clean/node_modules';
const PI = path.join(SRC, '@earendil-works/pi-coding-agent');
const OUT = 'C:/Users/12648/AppData/Local/Temp/pi-w3-150-6fa_ohbn/build/pi-apk';

const SKIP_TOP = new Set(['esbuild', '@esbuild', '@types']);
const SKIP_DIRS = new Set(['test', 'tests', '__tests__', '__test__', 'spec', 'specs',
  'examples', 'example', '.github', '.vscode', 'coverage', 'benchmark', 'benchmarks', 'website']);
const DROP_RE = /\.(map|d\.ts|d\.mts|d\.cts|tsbuildinfo)$/i;

let copied = 0, skipped = 0, bytes = 0;
function copyTree(src, dst, isRoot = false) {
  fs.mkdirSync(dst, { recursive: true });
  for (const e of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, e.name), d = path.join(dst, e.name);
    if (e.isDirectory()) {
      if (SKIP_DIRS.has(e.name)) { skipped++; continue; }
      if (isRoot && SKIP_TOP.has(e.name)) { skipped++; continue; }
      copyTree(s, d);
    } else if (e.isFile()) {
      if (DROP_RE.test(e.name)) { skipped++; continue; }
      fs.copyFileSync(s, d);
      copied++;
      try { bytes += fs.statSync(d).size; } catch {}
    } else if (e.isSymbolicLink()) {
      // 旧资产无 symlink（tar 检查：0 个）；为保持同构，跟随解析成普通文件
      const st = fs.statSync(s);
      if (st.isFile()) { fs.copyFileSync(s, d); copied++; bytes += st.size; } else skipped++;
    }
  }
}

fs.rmSync(OUT, { recursive: true, force: true });
// 1) pi 包本体（dist + package.json，含其自身嵌套 node_modules）
copyTree(PI, OUT);
// 2) 其余依赖（扁平/嵌套结构原样保留）
const others = fs.readdirSync(SRC, { withFileTypes: true })
  .filter((e) => e.isDirectory() && !SKIP_TOP.has(e.name) && e.name !== '@earendil-works')
  .map((e) => e.name);
copyTree(path.join(SRC, '@earendil-works'), path.join(OUT, 'node_modules', '@earendil-works'), false);
for (const name of others) copyTree(path.join(SRC, name), path.join(OUT, 'node_modules', name));
// 3) @earendil-works/pi-coding-agent 本身不重复放进 node_modules（它就是 pi-apk）
fs.rmSync(path.join(OUT, 'node_modules', '@earendil-works', 'pi-coding-agent'), { recursive: true, force: true });

console.log(`files=${copied} skipped=${skipped} raw=${(bytes / 1048576).toFixed(1)} MB`);
for (const probe of ['dist/bundle/cli.js', 'package.json', 'node_modules/jiti/package.json',
  'node_modules/yaml/package.json', 'node_modules/openai/package.json',
  'node_modules/@earendil-works/pi-ai/package.json', 'node_modules/@silvia-odwyer/photon-node/package.json']) {
  const p = path.join(OUT, probe);
  const ok = fs.existsSync(p);
  console.log(`  ${ok ? 'OK ' : 'MISS'} ${probe}`);
  if (ok && probe.endsWith('package.json')) {
    const j = JSON.parse(fs.readFileSync(p, 'utf8'));
    console.log(`        -> ${j.name}@${j.version}`);
  }
}
