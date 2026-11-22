import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join, relative, sep } from 'node:path';

const base = process.env.W4_BASE;
const roots = { v15: join(base, 'engine', 'pi-apk'), v13: join(base, 'engine130', 'pi-apk') };

function walk(root) {
  const out = new Map();
  const stack = [''];
  while (stack.length) {
    const rel = stack.pop();
    const dir = rel ? join(root, rel) : root;
    for (const name of readdirSync(dir)) {
      const r = rel ? rel + '/' + name : name;
      const full = join(root, r);
      const st = statSync(full);
      if (st.isDirectory()) stack.push(r);
      else out.set(r, { size: st.size, sha: createHash('sha256').update(readFileSync(full)).digest('hex') });
    }
  }
  return out;
}
const a = walk(roots.v15), b = walk(roots.v13);
const added = [...a.keys()].filter(k => !b.has(k)).sort();
const removed = [...b.keys()].filter(k => !a.has(k)).sort();
const changed = [...a.keys()].filter(k => b.has(k) && b.get(k).sha !== a.get(k).sha).sort();
const same = [...a.keys()].filter(k => b.has(k) && b.get(k).sha === a.get(k).sha).length;
const area = (p) => p.startsWith('node_modules/') ? 'node_modules/' + p.split('/')[1].replace(/^@[^/]+$/, m=>m) : (p.split('/')[0] || 'root');
const nm = (p) => { const m = p.match(/^node_modules\/((?:@[^/]+\/)?[^/]+)/); return m ? m[0] : 'node_modules/other'; };
const summary = { counts: { files15: a.size, files13: b.size, added: added.length, removed: removed.length, changed: changed.length, same }, addedNonNodeModules: added.filter(p=>!p.startsWith('node_modules/')), removedNonNodeModules: removed.filter(p=>!p.startsWith('node_modules/')), changedNonNodeModules: changed.filter(p=>!p.startsWith('node_modules/')), changedNodeModules: [...new Set(changed.filter(p=>p.startsWith('node_modules/')).map(nm))].sort(), addedNodeModules: [...new Set(added.filter(p=>p.startsWith('node_modules/')).map(nm))].sort(), removedNodeModules: [...new Set(removed.filter(p=>p.startsWith('node_modules/')).map(nm))].sort() };
writeFileSync(join(base, 'evidence', 'engine-tree-diff.json'), JSON.stringify(summary, null, 2));
console.log(JSON.stringify(summary, null, 2));
