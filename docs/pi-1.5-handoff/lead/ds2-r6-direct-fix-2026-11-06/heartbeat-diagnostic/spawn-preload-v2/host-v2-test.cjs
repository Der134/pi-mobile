'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const cp = require('node:child_process');
const root = process.argv[2];
assert(path.isAbsolute(root) && fs.statSync(root).isDirectory());
const secret = 'fake-sensitive-filename-4c3027';
const other = 'fake-sensitive-filename-b7d8e1';
const targets = [
  ['managed', path.join(root, 'pipocket-lens-assets/npm/node_modules/pi-lens/dist/index.js')],
  ['bundled', path.join(root, 'npm/pipocket-extensions/node_modules/pi-lens/dist/index.js')],
  ['other', path.join(root, 'fixture/pi-lens/dist/index.js')],
];
for (const [, target] of targets) {
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, "module.exports=(file,token)=>require('node:child_process').spawnSync(file,['--stdio',token]);\n");
}
const unknown = path.join(root, 'private', secret);
const unknown2 = path.join(root, 'private', other);
const baseline = targets.map(([, file]) => require(file)(unknown, secret).error?.code);
const log = require('./trace-core.cjs').install(root);
const observed = targets.map(([, file]) => require(file)(unknown, secret).error?.code);
assert.deepEqual(observed, baseline);
require(targets[0][1])(unknown2, secret);
const raw = fs.readFileSync(log, 'utf8');
const rows = raw.trim().split('\n').map(JSON.parse).filter(r => r.event === 'before');
assert(!raw.includes(root) && !raw.includes(secret) && !raw.includes(other));
assert.equal(rows.length, 4);
assert.deepEqual(rows.slice(0, 3).map(r => r.frameOwners[0]), ['managed','bundled','other']);
assert(rows.every(r => r.binary === '<other>' && /^[0-9a-f]{64}$/.test(r.binaryHash)));
assert.equal(rows[0].binaryHash, rows[1].binaryHash);
assert.equal(rows[1].binaryHash, rows[2].binaryHash);
assert.notEqual(rows[2].binaryHash, rows[3].binaryHash);
assert(rows.every(r => r.flags.includes('--stdio') && r.argCount === 2));
console.log(JSON.stringify({pass:true, baseline, observed, owners:rows.map(r=>r.frameOwners[0]), noRawPathsOrSecrets:true, sameNameSameHash:true, differentNameDifferentHash:true, rows:rows.length}));
