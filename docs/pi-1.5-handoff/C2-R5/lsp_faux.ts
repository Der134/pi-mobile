import fs from 'node:fs';
import crypto from 'node:crypto';
import {createFauxCore, fauxAssistantMessage, fauxToolCall} from '@earendil-works/pi-ai';
const root = '/data/data/com.pipocket.pipoc.debug/files/c2r5-project';
const sample = root + '/sample.ts';
const initial = fs.readFileSync(sample);
const log = (type: string, data: any) => fs.appendFileSync(root + '/lsp-events.jsonl', JSON.stringify({at:Date.now(), type, data}) + '\n');
const hash = () => crypto.createHash('sha256').update(fs.readFileSync(sample)).digest('hex');
const call = (name: string, args: any) => fauxAssistantMessage([fauxToolCall(name,args)], {stopReason:'toolUse'});
export default function(pi: any) {
  process.env.PI_LENS_DISABLE_TOOL_INSTALL = '1';
  const faux = createFauxCore({provider:'c2r5faux', api:'c2r5faux', models:[{id:'c2r5-model', name:'C2 R5 Faux'}], tokensPerSecond:100000});
  pi.registerProvider('c2r5faux', {name:'C2 R5 Faux', baseUrl:'http://127.0.0.1:0', apiKey:'dummy', api:faux.api, models:faux.models.map((m: any) => ({id:m.id, name:m.name, api:faux.api, reasoning:false, input:['text'], cost:m.cost, contextWindow:m.contextWindow, maxTokens:m.maxTokens})), streamSimple:faux.streamSimple});
  let phase = 0, identity: any = null;
  const set = (responses: any[]) => faux.setResponses([...responses, fauxAssistantMessage('C2 isolated phase complete.')]);
  set([call('pi_lens_activate_tools',{tools:['lsp_navigation','lens_diagnostic_mark']}), call('lens_diagnostics',{paths:['sample.ts'], mode:'full'})]);
  pi.on('tool_result', async (event: any) => {
    log('tool_result', {phase, event, sampleSha256:hash(), sample:fs.readFileSync(sample,'utf8')});
    if (event.toolName === 'lens_diagnostics') {
      const text = event.content?.map((x: any) => x.text ?? '').join('\n') ?? '';
      const lines = text.split('\n');
      const index = lines.findIndex((x: string) => x.includes('[typescript:2322]'));
      const line = lines[index];
      const match = line?.match(/L([0-9]+): (.*) \[([^:\]]+):([^\]]+)\]/);
      const header = lines.slice(0,index).reverse().find((x: string) => /^\S+\s+.*cwd=/.test(x));
      const file = header?.match(/^(\S+)\s+/)?.[1];
      if (match && file && event.details?.lspFilesConfirmed > 0 && match[3] === 'typescript' && match[4] === '2322') {
        identity = {path:file, line:Number(match[1]), message:match[2], rule:match[4], tool:match[3]};
        log('identity', {confirmed:event.details.lspFilesConfirmed, header, line, identity});
      }
    }
  });
  pi.on('agent_end', async () => {
    log('agent_end', {phase, identity, sampleSha256:hash()});
    if (phase === 0) {
      phase = 1;
      set([call('lsp_navigation',{operation:'definition',path:'sample.ts',line:3,character:15}), call('lens_diagnostics',{paths:['sample.ts'],mode:'full'})]);
      setTimeout(() => pi.sendUserMessage('Run warm diagnostic phase.'), 2000);
    } else if (phase === 1 && identity) {
      phase = 2;
      set([call('lens_diagnostic_mark',{...identity,disposition:'defer'})]);
      setTimeout(() => pi.sendUserMessage('Run diagnostic defer phase.'), 2000);
    } else if (phase === 2) {
      phase = 3;
      set([call('lens_diagnostics',{paths:['sample.ts'],mode:'full'}), call('lens_diagnostic_mark',{...identity,disposition:'suppress'})]);
      setTimeout(() => pi.sendUserMessage('Refresh deferred diagnostic and suppress.'), 2000);
    } else if (phase === 3) {
      phase = 4;
      set([call('lens_diagnostics',{paths:['sample.ts'],mode:'full'})]);
      setTimeout(() => pi.sendUserMessage('Refresh suppressed diagnostic.'), 2000);
    } else if (phase === 4) {
      const after = fs.readFileSync(sample,'utf8');
      fs.writeFileSync(sample,initial);
      log('fixture-restored', {phase, initial:initial.toString('utf8'), after, restoredSha256:hash(), expectedSha256:crypto.createHash('sha256').update(initial).digest('hex')});
      phase = 5;
      set([call('lens_diagnostics',{paths:['sample.ts'],mode:'full'})]);
      setTimeout(() => pi.sendUserMessage('Refresh the restored diagnostic.'), 2000);
    }
  });
  pi.on('session_start', async (_event: any, ctx: any) => {
    log('session_start', {cwd:ctx.cwd, trusted:ctx.isProjectTrusted(), initialSha256:hash(), node:process.version});
    if (fs.realpathSync(ctx.cwd) !== fs.realpathSync(root) || !ctx.isProjectTrusted()) { log('blocked','wrong cwd or untrusted'); return; }
    setTimeout(async () => {
      try {
        const model = ctx.modelRegistry.find('c2r5faux','c2r5-model');
        if (!model) { log('blocked','faux model absent'); return; }
        const ok = await pi.setModel(model); log('model_selected',{ok});
        if (ok === true) pi.sendUserMessage('Run cold diagnostic phase.');
      } catch (e: any) { log('error',e.stack ?? String(e)); }
    }, 6000);
  });
}
