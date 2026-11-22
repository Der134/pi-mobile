import fs from 'node:fs';
import {createFauxCore, fauxAssistantMessage, fauxToolCall} from '@earendil-works/pi-ai';
const root = '/data/data/com.pipocket.pipoc.debug/files/c2r5-probe';
const log = (type: string, data: any) => fs.appendFileSync(root + '/faux-events.jsonl', JSON.stringify({type, data}) + '\n');
export default function(pi: any) {
  process.env.PI_LENS_DISABLE_TOOL_INSTALL = '1';
  const faux = createFauxCore({provider:'c2r5faux', api:'c2r5faux', models:[{id:'c2r5-model', name:'C2 R5 Faux'}], tokensPerSecond:100000});
  faux.setResponses([
    fauxAssistantMessage([fauxToolCall('read_symbol', {symbol:'alpha', path:'c2r5-probe/sample.ts'})], {stopReason:'toolUse'}),
    fauxAssistantMessage([fauxToolCall('module_report', {path:'c2r5-probe/sample.ts'})], {stopReason:'toolUse'}),
    fauxAssistantMessage('C2 tree diagnostic probe complete.')
  ]);
  pi.registerProvider('c2r5faux', {name:'C2 R5 Faux', baseUrl:'http://127.0.0.1:0', apiKey:'dummy', api:faux.api, models:faux.models.map((m: any) => ({id:m.id, name:m.name, api:faux.api, reasoning:false, input:['text'], cost:m.cost, contextWindow:m.contextWindow, maxTokens:m.maxTokens})), streamSimple:faux.streamSimple});
  pi.on('tool_result', async (event: any) => log('tool_result', event));
  pi.on('agent_end', async () => log('agent_end', {}));
  pi.on('session_start', async (_event: any, ctx: any) => {
    log('session_start', {cwd:ctx.cwd, trusted:ctx.isProjectTrusted()});
    setTimeout(async () => {
      try {
        const model = ctx.modelRegistry.find('c2r5faux', 'c2r5-model');
        if (!model) { log('blocked', 'faux model absent'); return; }
        const ok = await pi.setModel(model); log('model_selected', {ok});
        if (ok === true) pi.sendUserMessage('Run isolated tree diagnostic.');
      } catch (e: any) { log('error', e.stack ?? String(e)); }
    }, 6000);
  });
}
