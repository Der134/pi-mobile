// Hold the real proper-lockfile lock (same lock pi/App/powerline use) for a bounded window.
// Args: <settingsFile> <holdMs> [flagDir] [tag] [patchJson]
// With patchJson: applies a real read-modify-write of the settings file while holding the lock
// (emulates the other writer's committed update landing before the App can read).
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const file = process.argv[2];
const holdMs = Number(process.argv[3] || 0);
const flagDir = process.argv[4] || '';
const tag = process.argv[5] || 'holder';
const patchJson = process.argv[6] || '';
const cli = process.env.PI_CLI;
const lockfile = createRequire(cli)('proper-lockfile');
const release = lockfile.lockSync(file, { realpath: false, stale: 10000 });
try {
  if (patchJson) {
    const settings = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
    Object.assign(settings, JSON.parse(patchJson));
    fs.writeFileSync(file, JSON.stringify(settings, null, 2) + '\n');
  }
  if (flagDir) fs.writeFileSync(path.join(flagDir, 'holder-locked-' + tag + '.flag'), new Date().toISOString());
  const until = Date.now() + holdMs;
  while (Date.now() < until) { /* hold */ }
} finally {
  release();
  if (flagDir) fs.writeFileSync(path.join(flagDir, 'holder-released-' + tag + '.flag'), new Date().toISOString());
}
console.log(JSON.stringify({ mode: 'lock-hold', tag, released: new Date().toISOString() }));
