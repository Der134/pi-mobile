// Real fixed-RPC powerline writer: one real pi 1.5.0 RPC session, then "/powerline placement <x>".
// Optional controlled handshake: HARNESS_FLAGS dir -> writes powerline-ready-<tag>.flag, waits for
// go-<tag>.flag / go-all.flag before sending the command (lets orchestration hold the common lock first).
import fs from 'node:fs';
import path from 'node:path';
import { beginSession } from './rpc.mjs';

const root = process.env.HARNESS_ROOT;
const placement = process.argv[2] || 'above';
const tag = process.argv[3] || 'pl';
if (!root) throw new Error('HARNESS_ROOT missing');
const flagDir = process.env.HARNESS_FLAGS || '';
const outDir = path.join(root, 'logs');
fs.mkdirSync(outDir, { recursive: true });
const session = beginSession();
try {
  const commands = await session.request({ type: 'get_commands' }, 60000);
  if (flagDir) {
    fs.writeFileSync(path.join(flagDir, 'powerline-ready-' + tag + '.flag'), new Date().toISOString());
    const go = path.join(flagDir, 'go-' + tag + '.flag');
    const goAll = path.join(flagDir, 'go-all.flag');
    const deadline = Date.now() + 60000;
    while (!fs.existsSync(go) && !fs.existsSync(goAll) && Date.now() < deadline) {
      await new Promise((r) => setTimeout(r, 25));
    }
    fs.writeFileSync(path.join(flagDir, 'powerline-write-start-' + tag + '.flag'), new Date().toISOString());
  }
  const response = await session.request({ type: 'prompt', message: '/powerline placement ' + placement }, 20000);
  let settings = null;
  try { settings = JSON.parse(fs.readFileSync(path.join(root, 'agent', 'settings.json'), 'utf8')); } catch (e) { settings = { error: String(e) }; }
  if (flagDir) fs.writeFileSync(path.join(flagDir, 'powerline-written-' + tag + '.flag'), new Date().toISOString());
  fs.writeFileSync(path.join(outDir, 'powerline-response-' + tag + '.json'), JSON.stringify({ placement, tag, commands, response, settings }, null, 2));
  if (response.type === 'timeout') { console.error('TIMEOUT'); process.exitCode = 3; }
  else if (!response.success) { console.error('response not success: ' + JSON.stringify(response)); process.exitCode = 4; }
} finally {
  await session.finish(path.join(outDir, 'powerline-raw-' + tag + '.json'), { killAfterMs: 1500 });
}
