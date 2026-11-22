import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
const [,, src, dest, out] = process.argv;
function walk(dir, base, acc) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    const rel = path.relative(base, p).replaceAll("\\", "/");
    if (e.isDirectory()) walk(p, base, acc);
    else if (e.isFile()) {
      const h = crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");
      acc.push({ rel, size: fs.statSync(p).size, sha256: h });
    }
  }
  return acc;
}
const a = walk(src, src, []);
const b = walk(dest, dest, []);
a.sort((x,y)=>x.rel.localeCompare(y.rel));
b.sort((x,y)=>x.rel.localeCompare(y.rel));
const mapA = new Map(a.map(x=>[x.rel,x]));
const mapB = new Map(b.map(x=>[x.rel,x]));
const missing = a.filter(x=>!mapB.has(x.rel)).map(x=>x.rel);
const extra = b.filter(x=>!mapA.has(x.rel)).map(x=>x.rel);
const diff = a.filter(x=>mapB.has(x.rel) && mapB.get(x.rel).sha256 !== x.sha256).map(x=>x.rel);
const res = { srcCount: a.length, destCount: b.length, missing, extra, diff, equal: missing.length===0 && extra.length===0 && diff.length===0 };
fs.writeFileSync(out, JSON.stringify(res, null, 1));
console.log(JSON.stringify({ srcCount: a.length, destCount: b.length, missing: missing.length, extra: extra.length, diff: diff.length, equal: res.equal, missingSample: missing.slice(0,10), extraSample: extra.slice(0,10), diffSample: diff.slice(0,10) }, null, 1));
