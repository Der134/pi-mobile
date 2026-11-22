import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { beginSession } from './w4-rpc.mjs';

const root = process.env.W4_ROOT;
const variant = process.argv[2];
const widgetsOff = process.argv.includes('--widgets-off');
const label = widgetsOff ? `${variant}-widgets-off` : variant;
assert(root && ['before', 'after'].includes(variant));
const packageRoot = process.env.W4_POWERLINE_PKG || path.join(root, 'runtime/npm/pipocket-extensions/node_modules/pi-powerline-footer');
const agent = path.join(root, 'agent');
for (const dir of ['agent', 'home', 'cwd', 'logs', 'tmp']) fs.mkdirSync(path.join(root, dir), {recursive:true});
process.env.PI_CODING_AGENT_DIR = agent;
process.env.HOME = path.join(root, 'home');
process.env.USERPROFILE = process.env.HOME;
const settings = {extensions:[path.join(packageRoot,'index.ts')], powerline:{welcome:false,workingVibes:{enabled:false}}, packages:[], sentinel:{keep:42}};
fs.writeFileSync(path.join(agent, 'settings.json'), JSON.stringify(settings));
const require = createRequire(import.meta.url);
const { createJiti } = require(path.join(root,'runtime/npm/pipocket-extensions/node_modules/jiti'));
const jiti = createJiti(import.meta.url);
const { PowerlineQueueStore } = await jiti.import(path.join(packageRoot,'queue/store.ts'));
const store = new PowerlineQueueStore();
for (const prior of store.list()) store.clear(prior.id);
const queued = store.add({text:'probe-C4-queued-text', intent:'follow-up', target:{kind:'global'}, source:{cwd:path.join(root,'cwd')}});
fs.writeFileSync(path.join(agent,'powerline-footer/stash-history.json'),JSON.stringify({version:1,history:['probe-C4-stashed-text']}));
const session = beginSession({env:widgetsOff ? {POWERLINE_DEBUG_PERF:'1',POWERLINE_PERF_WIDGETS:'0'} : {}});
const commands = await session.request({type:'get_commands'},60000);
assert(commands.success,JSON.stringify(commands));
assert(commands.data.commands.some(c => c.name === 'queue'));
const seen = new Set();
const dialogs = [];
const respond = setInterval(() => {
  for (const entry of session.transcript) {
    const f = entry.obj;
    if (entry.dir !== 'out' || f.type !== 'extension_ui_request' || f.method !== 'select' || seen.has(f.id)) continue;
    seen.add(f.id);
    dialogs.push(f);
    const options = f.options;
    const selected = f.title.startsWith('Queue item') ? options.find(o => o.includes('Edit in prompt'))
      : f.title === 'Stashed prompt' ? options.find(o => o === 'Insert') : options[0];
    session.respond(f.id,{value:selected});
  }
},20);
const queueResponse = await session.request({type:'prompt',message:'/queue'},10000);
const stashResponse = await session.request({type:'prompt',message:'/stash-history'},10000);
clearInterval(respond);
await session.sleep(300);
const ended = await session.finish(path.join(root,'logs',`${label}-raw.json`),{killAfterMs:2000});
const frames = session.transcript.filter(e=>e.dir==='out').map(e=>e.obj);
const editor = frames.filter(f=>f.type==='extension_ui_request' && f.method==='set_editor_text').map(f=>f.text);
const result = {variant,widgetsOff,queued,queueResponse,stashResponse,dialogs,editor,queueAfter:store.get(queued.id),ended,
  statusWidgetFrames:frames.filter(f=>f.type==='extension_ui_request' && f.widgetKey==='powerline-status'),
  queueWidgetFrames:frames.filter(f=>f.type==='extension_ui_request' && f.widgetKey==='powerline-queue-preview'),
  expected:{dialogs:5,editor:['probe-C4-queued-text','probe-C4-stashed-text'],queueStatus:'sent'}};
fs.writeFileSync(path.join(root,'logs',`${label}-result.json`),JSON.stringify(result,null,2));
console.log(JSON.stringify({variant,dialogs:dialogs.length,editor,queueStatus:result.queueAfter.status}));
assert.equal(dialogs.length,5,'RPC queue/stash must expose the existing selection flow');
assert.deepEqual(editor,result.expected.editor);
assert.equal(result.queueAfter.status,'sent');
if (widgetsOff) assert(!frames.some(f=>f.method==='setWidget' && f.widgetLines));
