import fs from 'node:fs';
import path from 'node:path';
import {beginSession} from './w4-rpc.mjs';
const root=process.env.W4_ROOT;
const steps=[
 {toolCall:{name:'pi_lens_activate_tools',arguments:{tools:['lsp_navigation']}}},
 {toolCall:{name:'lsp_navigation',arguments:{operation:'definition',path:'sample.ts',line:3,character:15}}},
 {toolCall:{name:'lsp_navigation',arguments:{operation:'references',path:'sample.ts',line:1,character:17}}},
 {toolCall:{name:'lens_diagnostics',arguments:{paths:['sample.ts'],mode:'full'}}},
 {toolCall:{name:'lsp_navigation',arguments:{operation:'definition',path:'sample.ts',line:3,character:15}}},
 {toolCall:{name:'lsp_navigation',arguments:{operation:'references',path:'sample.ts',line:1,character:17}}},
 {toolCall:{name:'lens_diagnostics',arguments:{paths:['sample.ts'],mode:'full'}}},
 {text:'LSP probe finished.'}
];
fs.writeFileSync(path.join(root,'logs','input.json'),JSON.stringify({steps,sample:fs.readFileSync(path.join(root,'cwd','sample.ts'),'utf8')},null,2));
const args=process.env.C2_APPROVE === '1' ? ['--approve','-e',process.env.C2_LENS] : ['-e',process.env.C2_LENS];
const session=beginSession({args,env:{W1_FAUX_SCRIPT:JSON.stringify(steps),TMPDIR:path.join(root,'tmp'),TEMP:path.join(root,'tmp'),TMP:path.join(root,'tmp')}});
await session.sleep(2000);
const models=await session.request({type:'get_available_models'},60000);
const selected=await session.request({type:'set_model',provider:'w1faux',modelId:'w1-model'},60000);
const prompt=await session.request({type:'prompt',message:'Run local language-server checks.'},60000);
const settled=await session.waitFor(o=>o.type==='agent_settled',150000);
await session.finish(path.join(root,'logs','lens-raw.json'));
fs.writeFileSync(path.join(root,'logs','result.json'),JSON.stringify({models,selected,prompt,settled},null,2));
if(!settled || selected.success===false) process.exitCode=1;
