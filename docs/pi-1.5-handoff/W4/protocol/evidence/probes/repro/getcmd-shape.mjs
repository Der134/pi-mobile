import fs from 'node:fs';
const p = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/W4/packages/evidence/logs/p0-load-raw.json';
const j = JSON.parse(fs.readFileSync(p, 'utf8'));
function walk(o, cb) { if (!o || typeof o !== 'object') return; cb(o); for (const v of Object.values(o)) walk(v, cb); }
let found = null;
walk(j, (o) => { if (o && o.type === 'response' && o.command === 'get_commands' && o.data && Array.isArray(o.data.commands)) found = o.data.commands; });
if (!found) { console.log('no get_commands response found; top keys', Object.keys(j)); process.exit(0); }
const web = found.find((c) => c.name === 'websearch');
console.log('websearch entry:', JSON.stringify(web, null, 1));
console.log('entry keys:', Object.keys(web));
console.log('has top-level path:', 'path' in web);
