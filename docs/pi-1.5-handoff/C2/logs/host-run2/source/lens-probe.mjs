// C2: pi-lens 4.4.8 through pi 1.5.0 RPC; faux is loaded from agent/extensions.
import fs from 'node:fs';
import path from 'node:path';
import { beginSession } from './w4-rpc.mjs';
const root=process.env.W4_ROOT;
const sample=path.join(root,'cwd','sample.ts');
const before=fs.readFileSync(sample,'utf8');
const steps=[
 {toolCall:{name:'pi_lens_activate_tools',arguments:{tools:['ast_grep_search','ast_grep_replace','ast_grep_outline','lsp_navigation','lens_diagnostic_mark']}}},
 {toolCall:{name:'ast_grep_outline',arguments:{paths:['sample.ts'],items:'structure',view:'signatures'}}},
 {toolCall:{name:'ast_grep_search',arguments:{lang:'typescript',paths:['sample.ts'],pattern:'alpha($$$ARGS)'}}},
 {toolCall:{name:'read_symbol',arguments:{symbol:'alpha',path:'sample.ts'}}},
 {toolCall:{name:'read_enclosing',arguments:{path:'sample.ts',line:2}}},
 {toolCall:{name:'symbol_search',arguments:{query:'alpha',lang:'typescript'}}},
 {toolCall:{name:'module_report',arguments:{path:'sample.ts'}}},
 {toolCall:{name:'project_report',arguments:{view:'compact'}}},
 {toolCall:{name:'effective_config',arguments:{}}},
 {toolCall:{name:'lens_diagnostics',arguments:{paths:['sample.ts'],mode:'full'}}},
 {toolCall:{name:'lsp_navigation',arguments:{operation:'definition',path:'sample.ts',line:11,character:11}}},
 {toolCall:{name:'ast_grep_replace',arguments:{lang:'typescript',paths:['sample.ts'],pattern:'alpha($$$ARGS)',rewrite:'alphaRenamed($$$ARGS)',apply:false}}},
 {toolCall:{name:'ast_grep_replace',arguments:{lang:'typescript',paths:['sample.ts'],pattern:'alpha($$$ARGS)',rewrite:'alphaRenamed($$$ARGS)',apply:true}}},
 {toolCall:{name:'lens_diagnostic_mark',arguments:{path:'sample.ts',line:2,message:'C2 non-existent diagnostic',disposition:'defer'}}},
 {toolCall:{name:'symbol_search',arguments:{query:'alpha',lang:'typescript'}}},
 {toolCall:{name:'project_report',arguments:{view:'compact'}}},
 {text:'C2 probe done.'}
];
fs.writeFileSync(path.join(root,'logs','probe-input.json'),JSON.stringify({sample:before,steps},null,2));
const s=beginSession({args:['-e',process.env.C2_LENS],env:{W1_FAUX_SCRIPT:JSON.stringify(steps),TMPDIR:path.join(root,'tmp'),TEMP:path.join(root,'tmp'),TMP:path.join(root,'tmp')}});
await s.sleep(2000);
const models=await s.request({type:'get_available_models'},60000);
const selected=await s.request({type:'set_model',provider:'w1faux',modelId:'w1-model'},60000);
const prompt=await s.request({type:'prompt',message:'Run the local lens sample checks.'},60000);
const settled=await s.waitFor(o=>o.type==='agent_settled',120000);
await s.finish(path.join(root,'logs','lens-raw.json'));
fs.writeFileSync(path.join(root,'logs','probe-result.json'),JSON.stringify({models,selected,prompt,settled,after:fs.readFileSync(sample,'utf8')},null,2));
if (!settled || selected.success===false) process.exitCode=1;
