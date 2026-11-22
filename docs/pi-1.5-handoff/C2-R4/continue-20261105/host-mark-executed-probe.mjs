import fs from 'node:fs';
import path from 'node:path';
import { beginSession } from './w4-rpc.mjs';
const root = process.env.W4_ROOT;
const call = (name, args) => ({toolCall: {name, arguments: args}});
const steps = [
  call('pi_lens_activate_tools', {tools: ['lsp_navigation']}),
  call('lsp_navigation', {operation:'definition', path:'sample.ts', line:3, character:15}),
  call('lens_diagnostics', {paths:['sample.ts'], mode:'full'}),
  call('lens_diagnostics', {paths:['sample.ts'], mode:'full', waitMs:8000}),
  call('read_symbol', {symbol:'alpha', path:'sample.ts'}),
  call('read_enclosing', {path:'sample.ts', line:2}),
  call('module_report', {path:'sample.ts'}),
  {text:'C2 host diagnostic experiment complete.'}
];
fs.writeFileSync(path.join(root,'logs','input.json'),JSON.stringify(steps,null,2));
const s=beginSession({args:['--approve','-e',process.env.C2_LENS],env:{W1_FAUX_SCRIPT:JSON.stringify(steps),TMPDIR:path.join(root,'tmp'),TEMP:path.join(root,'tmp'),TMP:path.join(root,'tmp')}});
let models,selected,prompt,settled;
try {
 await s.sleep(2000);
 models=await s.request({type:'get_available_models'},30000);
 const found=models?.data?.models?.find(x=>x.provider==='w1faux'&&x.id==='w1-model');
 if (!models.success || !found) throw new Error('isolated faux model unavailable; no prompt sent');
 selected=await s.request({type:'set_model',provider:'w1faux',modelId:'w1-model'},30000);
 if (!selected.success || selected.data?.provider!=='w1faux' || selected.data?.id!=='w1-model') throw new Error('faux selection failed; no prompt sent');
 prompt=await s.request({type:'prompt',message:'Run isolated C2 host diagnostic experiment.'},30000);
 settled=await s.waitFor(o=>o.type==='agent_settled',150000);
 if(!settled) throw new Error('agent did not settle');
} catch(e) {fs.writeFileSync(path.join(root,'logs','failure.txt'),String(e));process.exitCode=1;}
finally {
 await s.finish(path.join(root,'logs','lens-raw.json'));
 fs.writeFileSync(path.join(root,'logs','result.json'),JSON.stringify({models,selected,prompt,settled},null,2));
}
