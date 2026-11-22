// 查找 pi 1.0.4 的扩展发现目录规则（零成本，本地静态）。
import * as fs from 'node:fs';
import * as path from 'node:path';

const root = process.argv[2];
function walk(d, out = []) {
  for (const e of fs.readdirSync(d, { withFileTypes: true })) {
    const p = path.join(d, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (e.name.endsWith('.js')) out.push(p);
  }
  return out;
}
const pats = [
  /getProjectConfigDir\([^)]*\)\s*,\s*"extensions"/g,
  /"extensions"\s*\)/g,
  /`[^`]*extensions[^`]*`/g,
  /join\([^)]*"extensions"[^)]*\)/g,
];
const keys = ['extensionDirs', 'projectExtensions', 'extensionScanDirs', 'discoverExtensions', 'loadExtensions'];
for (const f of walk(path.join(root, 'dist'))) {
  const t = fs.readFileSync(f, 'utf8');
  if (!keys.some((k) => t.includes(k))) continue;
  const rel = path.relative(root, f);
  for (const re of pats) {
    let m;
    let n = 0;
    while ((m = re.exec(t)) !== null && n < 4) {
      const s = Math.max(0, m.index - 90);
      console.log(`${rel} :: …${t.slice(s, m.index + m[0].length + 60).replace(/\s+/g, ' ')}`);
      n++;
    }
  }
}
