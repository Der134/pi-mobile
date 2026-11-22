// DS4: four RPC dialog primitives + concurrency + timeout via own fixture extension.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import { beginSession } from './w4-rpc.mjs';

const base = process.env.W4_ROOT;
assert(base);
const root = path.join(base,'dialogcase');
for (const dir of ['agent','cwd','home','logs']) fs.mkdirSync(path.join(root,dir),{recursive:true});
process.env.W4_ROOT = root;
const outFile = path.join(root,'logs/dialog-steps.json');
process.env.DS4_DIALOG_OUT = outFile;
fs.writeFileSync(path.join(root,'agent/settings.json'), JSON.stringify({packages:[], extensions:[
  fileURLToPath(new URL('../ds4-dialog-probe.ts',import.meta.url))]}));
const session = beginSession({env:{DS4_DIALOG_OUT: outFile}});
const seen = new Set();
const reqs = [];
const responses = [];
function reply(f){
  if (!f.title || seen.has(f.id)) return;
  const t = f.title;
  const done = (payload) => { seen.add(f.id); reqs.push({id:f.id,method:f.method,title:f.title,message:f.message??null,options:f.options??null,placeholder:f.placeholder??null,prefill:f.prefill??null,timeout:f.timeout??null}); session.respond(f.id,payload); responses.push({id:f.id,payload}); };
  if (f.method==='select' && t==='DS4 select probe') done({value:'Beta'});
  else if (f.method==='confirm' && t==='DS4 confirm probe') done({confirmed:true});
  else if (f.method==='input' && t==='DS4 input probe') done({value:'ds4-input'});
  else if (f.method==='editor' && t==='DS4 editor probe') done({value:'edited-ds4'});
  else if (f.method==='select' && t==='DS4 concurrent select') done({value:'Two'});
  else if (f.method==='confirm' && t==='DS4 concurrent confirm') done({confirmed:false});
  else if (f.method==='select' && t==='DS4 timeout select') { if (!seen.has(f.id)) { seen.add(f.id); reqs.push({id:f.id,method:f.method,title:f.title,message:null,options:f.options??null,placeholder:null,prefill:null,timeout:f.timeout??null}); } }
}
const timer = setInterval(() => { for (const e of session.transcript) if (e.dir==='out') reply(e.obj); }, 15);
let result;
try {
  await session.request({type:'get_commands'},60000);
  assert((await session.request({type:'prompt',message:'/ds4-dialogs'},10000)).success);
  assert(await session.waitFor(f=>f.method==='notify' && String(f.message).includes('DS4 dialogs probe done'),20000),'dialogs done notify');
  clearInterval(timer);
  await session.sleep(300);
  const steps = JSON.parse(fs.readFileSync(outFile,'utf8'));
  const frames = session.transcript.filter(e=>e.dir==='out').map(e=>e.obj);
  const timeoutFrame = frames.find(f=>f.method==='select' && f.title==='DS4 timeout select');
  result = {steps, dialogRequests:reqs, responses, timeoutFrame: timeoutFrame ?? null,
    config:null};
  fs.writeFileSync(path.join(root,'logs/result.json'),JSON.stringify(result,null,2));
} finally { clearInterval(timer); await session.finish(path.join(root,'logs/raw.json'),{killAfterMs:3000}); }
const byKind = Object.fromEntries(result.steps.map(s=>[s.kind,s]));
console.log(JSON.stringify(result, null, 1).slice(0,4000));
assert.equal(byKind.select.value,'Beta');
assert.equal(byKind.confirm.value,true);
assert.equal(byKind.input.value,'ds4-input');
assert.equal(byKind.editor.value,'edited-ds4');
assert.equal(byKind.concurrent.select,'Two');
assert.equal(byKind.concurrent.confirm,false);
assert.equal(byKind.timeout.value,null);
assert(byKind.timeout.elapsedMs>=550 && byKind.timeout.elapsedMs<6000,'timeout elapsed');
assert.equal(result.dialogRequests.length,7,'7 dialog requests (4 kinds + 2 concurrent + 1 timeout)');
assert(result.timeoutFrame && result.timeoutFrame.timeout===600,'timeout field surfaced in frame');
const concurrentFrames = result.dialogRequests.filter(r=>String(r.title).startsWith('DS4 concurrent'));
assert.equal(concurrentFrames.length,2,'both concurrent dialogs reached the host');
console.log('DS4 dialog primitives OK');
