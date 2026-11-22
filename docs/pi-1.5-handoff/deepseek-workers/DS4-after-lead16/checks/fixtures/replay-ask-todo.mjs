// DS4: rpiv-ask 2.15.0 (select/input/cancel) + rpiv-todo 2.15.0 (create/list/update/delete) on fixed pi 1.5.0.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import { beginSession } from './w4-rpc.mjs';

const base = process.env.W4_ROOT;
assert(base);
const root = path.join(base,'askcase');
for (const dir of ['agent','cwd','home','logs']) fs.mkdirSync(path.join(root,dir),{recursive:true});
process.env.W4_ROOT = root;
const NM = path.join(base,'runtime/npm/pipocket-extensions/node_modules');
fs.writeFileSync(path.join(root,'agent/settings.json'), JSON.stringify({packages:[], extensions:[
  path.join(NM,'@juicesharp/rpiv-ask-user-question/index.ts'),
  path.join(NM,'@juicesharp/rpiv-todo/index.ts')]}));
const script = [
  {toolCall:{name:'ask_user_question',arguments:{questions:[{question:'DS4 single select question?',header:'DS4',options:[{label:'Alpha',description:'first option'},{label:'Beta',description:'second option'}]}]}}},
  {toolCall:{name:'ask_user_question',arguments:{questions:[{question:'DS4 multi question?',header:'DS4M',options:[{label:'One',description:'1'},{label:'Two',description:'2'},{label:'Three',description:'3'}],multiSelect:true}]}}},
  {toolCall:{name:'ask_user_question',arguments:{questions:[{question:'DS4 cancel question?',header:'DS4C',options:[{label:'Yes',description:'y'},{label:'No',description:'n'}]}]}}},
  {toolCall:{name:'todo',arguments:{action:'create',subject:'DS4 probe task',description:'own probe only'}}},
  {toolCall:{name:'todo',arguments:{action:'list'}}},
  {toolCall:{name:'todo',arguments:{action:'update',id:1,status:'completed'}}},
  {toolCall:{name:'todo',arguments:{action:'delete',id:1}}},
  {text:'DS4 ask and todo probe ended.'}
];
const session = beginSession({args:['-e',fileURLToPath(new URL('./w1-faux.ts',import.meta.url))],env:{W1_FAUX_SCRIPT:JSON.stringify(script)}});
const seen = new Set();
const dialogLog = [];
function respondDialog(f){
  if (!f.title || seen.has(f.id)) return;
  const t = f.title;
  if (f.method === 'select' && t.includes('DS4 single select question')) { seen.add(f.id); dialogLog.push(f); session.respond(f.id,{value:f.options[0]}); }
  else if (f.method === 'input' && t.includes('DS4 multi question')) { seen.add(f.id); dialogLog.push(f); session.respond(f.id,{value:'1,3'}); }
  else if (f.method === 'select' && t.includes('DS4 cancel question')) { seen.add(f.id); dialogLog.push(f); session.respond(f.id,{cancelled:true}); }
}
const timer = setInterval(() => {
  for (const e of session.transcript) if (e.dir==='out') respondDialog(e.obj);
}, 15);
let result;
try {
  await session.request({type:'get_commands'},60000);
  await session.request({type:'set_model',provider:'w1faux',modelId:'w1-model'},10000);
  await session.request({type:'prompt',message:'Run DS4 ask and todo samples.'},10000);
  assert(await session.waitFor(f=>f.type==='agent_settled',60000),'agent_settled');
  clearInterval(timer);
  const messages = (await session.request({type:'get_messages'},10000)).data.messages;
  const todosCmd = await session.request({type:'prompt',message:'/todos'},10000);
  await session.sleep(400);
  const out = session.transcript.filter(e=>e.dir==='out').map(e=>e.obj);
  result = {dialogRequests:dialogLog, messages, todosOk:todosCmd.success,
    notify:out.filter(f=>f.method==='notify').map(f=>f.message),
    entryAppended:out.filter(f=>f.type==='entry_appended').map(f=>f.entry?.customType ?? f.customType ?? null),
    toolbar:out.filter(f=>f.method==='setStatus').map(f=>({key:f.statusKey,text:f.statusText}))};
  fs.writeFileSync(path.join(root,'logs/result.json'),JSON.stringify(result,null,2));
} finally { clearInterval(timer); await session.finish(path.join(root,'logs/raw.json'),{killAfterMs:3000}); }
const tools = result.messages.filter(m=>m.role==='toolResult');
const text = (m)=> (m.content||[]).filter(c=>c.type==='text').map(c=>c.text).join('\n');
console.log(JSON.stringify({dialogs:result.dialogRequests.length, toolCount:tools.length,
  names:tools.map(t=>t.toolName), notify:result.notify, entries:result.entryAppended},null,1));
assert.equal(tools.length,7,'3 ask + 4 todo tool results');
assert(tools[0].toolName==='ask_user_question' && text(tools[0]).includes('Alpha'));
assert(tools[1].toolName==='ask_user_question' && text(tools[1]).includes('One') && text(tools[1]).includes('Three'));
assert(tools[2].toolName==='ask_user_question' && /declin|cancel/i.test(text(tools[2])));
assert(text(tools[3]).includes('Created #1'));
assert(tools[4].toolName==='todo' && text(tools[4]).includes('DS4 probe task'));
assert(/completed/i.test(text(tools[5])));
assert(/deleted|Deleted/i.test(text(tools[6])));
assert(result.notify.some(n=>n.includes('No todos yet')));
console.log('DS4 ask/todo probe OK');
