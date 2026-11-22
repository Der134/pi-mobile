// Real pi 1.5.0 FileSettingsStorage writer (dist/core/settings-manager.js class).
// Args: <agentDir> <cwd> <patchJson> [holdMs] [flagDir] [tag]
// With flagDir: writes pi-ready-<tag>.flag, waits for go-<tag>.flag / go-all.flag before locking.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const agentDir = process.argv[2];
const cwd = process.argv[3];
const patch = JSON.parse(process.argv[4]);
const holdMs = Number(process.argv[5] || 0);
const flagDir = process.argv[6] || '';
const tag = process.argv[7] || 'pi';
const waitGo = process.argv[8] !== '0';
const settingsManagerPath = process.env.PI_SETTINGS_MANAGER;
if (!settingsManagerPath) throw new Error('PI_SETTINGS_MANAGER missing');
const mod = await import(pathToFileURL(settingsManagerPath).href);
const storage = new mod.FileSettingsStorage(cwd, agentDir);
fs.mkdirSync(agentDir, { recursive: true });
const started = new Date().toISOString();
if (flagDir) {
  fs.mkdirSync(flagDir, { recursive: true });
  fs.writeFileSync(path.join(flagDir, 'pi-ready-' + tag + '.flag'), started);
  const go = path.join(flagDir, 'go-' + tag + '.flag');
  const goAll = path.join(flagDir, 'go-all.flag');
  const deadline = Date.now() + 60000;
  while (waitGo && !fs.existsSync(go) && !fs.existsSync(goAll) && Date.now() < deadline) {
    await new Promise((r) => setTimeout(r, 25));
  }
  fs.writeFileSync(path.join(flagDir, 'pi-lock-start-' + tag + '.flag'), new Date().toISOString());
}
let acquired = null;
storage.withLock('global', (current) => {
  acquired = new Date().toISOString();
  if (flagDir) fs.writeFileSync(path.join(flagDir, 'pi-holding-' + tag + '.flag'), acquired);
  const parsed = current ? JSON.parse(current) : {};
  Object.assign(parsed, patch);
  if (holdMs > 0) {
    const until = Date.now() + holdMs;
    while (Date.now() < until) { /* hold the real pi lock */ }
  }
  return JSON.stringify(parsed, null, 2);
});
const after = fs.readFileSync(path.join(agentDir, 'settings.json'), 'utf8');
if (flagDir) fs.writeFileSync(path.join(flagDir, 'pi-written-' + tag + '.flag'), new Date().toISOString());
console.log(JSON.stringify({ mode: 'pi-write', tag, started, acquired,
  finished: new Date().toISOString(), patch, settingsAfter: after }));
