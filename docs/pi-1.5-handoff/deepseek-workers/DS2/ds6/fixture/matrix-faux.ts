// DS6 matrix fixture: drives the real lens tools through a faux model, writes raw events.
// Adapted by DS2 from lead/direct-fixes/C2-matrix/fixture/matrix-faux.ts (same phases and criteria);
// positions match ds6/fixture/sample.ts (definition line 2, reference line 6 char 13, TS6133 line 3).
import fs from 'node:fs';
import crypto from 'node:crypto';
import { createFauxCore, fauxAssistantMessage, fauxToolCall } from '@earendil-works/pi-ai';

const root = process.env.C2_MATRIX_ROOT!;
const sample = root + '/sample.ts';
const initial = fs.readFileSync(sample);
const hash = () => crypto.createHash('sha256').update(fs.readFileSync(sample)).digest('hex');
const log = (type: string, data: any) => fs.appendFileSync(root + '/matrix-events.jsonl', JSON.stringify({ at: Date.now(), type, data }) + '\n');
const call = (name: string, args: any) => fauxAssistantMessage([fauxToolCall(name, args)], { stopReason: 'toolUse' });

export default function (pi: any) {
  const faux = createFauxCore({ provider: 'ds6faux', api: 'ds6faux', models: [{ id: 'ds6-model', name: 'DS6 Faux' }], tokensPerSecond: 100000 });
  pi.registerProvider('ds6faux', { name: 'DS6 Faux', baseUrl: 'http://127.0.0.1:0', apiKey: 'dummy', api: faux.api,
    models: faux.models.map((m: any) => ({ id: m.id, name: m.name, api: faux.api, reasoning: false, input: ['text'], cost: m.cost, contextWindow: m.contextWindow, maxTokens: m.maxTokens })),
    streamSimple: faux.streamSimple });
  let phase = 0, identity: any = null;
  const set = (calls: any[]) => faux.setResponses([...calls, fauxAssistantMessage('DS6 matrix phase complete.')]);
  set([
    call('pi_lens_activate_tools', { tools: ['ast_grep_search', 'ast_grep_replace', 'ast_grep_outline', 'lsp_navigation', 'lens_diagnostic_mark'] }),
    call('read_symbol', { symbol: 'alpha', path: 'sample.ts' }),
    call('read_enclosing', { path: 'sample.ts', line: 2 }),
    call('module_report', { path: 'sample.ts' }),
    call('lsp_navigation', { operation: 'definition', path: 'sample.ts', line: 6, character: 13 }),
    call('lens_diagnostics', { paths: ['sample.ts'], mode: 'full' }),
    call('effective_config', {}),
    call('ast_grep_search', { lang: 'typescript', paths: ['sample.ts'], pattern: 'alpha($$$ARGS)' }),
    call('ast_grep_replace', { lang: 'typescript', paths: ['sample.ts'], pattern: 'alpha($$$ARGS)', rewrite: 'alphaRenamed($$$ARGS)', apply: false }),
    call('ast_grep_replace', { lang: 'typescript', paths: ['sample.ts'], pattern: 'alpha($$$ARGS)', rewrite: 'alphaRenamed($$$ARGS)', apply: true }),
    call('ast_grep_outline', { paths: ['sample.ts'], items: 'structure', view: 'signatures' }),
    call('symbol_search', { query: 'alpha', lang: 'typescript' }),
    call('project_report', { view: 'compact' })
  ]);
  pi.on('tool_result', async (event: any) => {
    log('tool_result', { phase, event, sampleSha256: hash() });
    if (event.toolName === 'lens_diagnostics') {
      const text = event.content?.map((x: any) => x.text ?? '').join('\n') ?? '';
      const lines = text.split('\n');
      const i = lines.findIndex((x: string) => x.includes('[typescript:6133]'));
      if (i >= 0) {
        const match = lines[i].match(/L([0-9]+): (.*) \[([^:\]]+):([^\]]+)\]/);
        const header = lines.slice(0, i).reverse().find((x: string) => /^\S+\s+.*cwd=/.test(x));
        const file = header?.match(/^(\S+)\s+/)?.[1];
        if (match && file && (event.details?.lspFilesConfirmed ?? 0) > 0 && match[3] === 'typescript' && match[4] === '6133') {
          identity = { path: file, line: Number(match[1]), message: match[2], rule: match[3] + ':' + match[4], tool: 'lsp' };
          log('identity', { confirmed: event.details.lspFilesConfirmed, header, identity });
        }
      }
    }
    if (event.toolName === 'ast_grep_replace' && event.input?.apply === true) {
      fs.writeFileSync(sample, initial);
      log('replace_restored', { restoredSha256: hash(), expectedSha256: crypto.createHash('sha256').update(initial).digest('hex') });
    }
  });
  pi.on('agent_end', async () => {
    log('agent_end', { phase, sampleSha256: hash() });
    if (phase === 0) {
      phase = 1;
      set([call('symbol_search', { query: 'alpha', lang: 'typescript' }), call('project_report', { view: 'compact' }), call('lens_diagnostics', { paths: ['sample.ts'], mode: 'full' })]);
      setTimeout(() => pi.sendUserMessage('Inspect bounded index after waiting.'), 20000);
    } else if (phase === 1 && identity) {
      phase = 2;
      set([call('lens_diagnostic_mark', { ...identity, disposition: 'defer' })]);
      setTimeout(() => pi.sendUserMessage('Mark deferred diagnostic.'), 2000);
    } else if (phase === 2) {
      phase = 3;
      set([call('lens_diagnostics', { paths: ['sample.ts'], mode: 'full' })]);
      setTimeout(() => pi.sendUserMessage('Refresh then suppress diagnostic.'), 2000);
    } else if (phase === 3) {
      phase = 4;
      set([call('lens_diagnostic_mark', { ...identity, disposition: 'suppress' })]);
      setTimeout(() => pi.sendUserMessage('Suppress the refreshed independent diagnostic.'), 2000);
    } else if (phase === 4) {
      phase = 5;
      set([call('lens_diagnostics', { paths: ['sample.ts'], mode: 'full' })]);
      setTimeout(() => pi.sendUserMessage('Refresh suppressed diagnostic.'), 2000);
    } else if (phase === 5) {
      const after = fs.readFileSync(sample, 'utf8');
      fs.writeFileSync(sample, initial);
      log('suppression_restored', { after, restoredSha256: hash(), expectedSha256: crypto.createHash('sha256').update(initial).digest('hex'), phase5: true });
      // fresh-session probes may keep the session alive instead of finishing here
      if (process.env.DS6_FRESH_KEEP === '1') return;
      phase = 6;
      set([call('lens_diagnostics', { paths: ['sample.ts'], mode: 'full' })]);
      setTimeout(() => pi.sendUserMessage('Refresh restored diagnostic.'), 2000);
    } else {
      log('fixture_final', { sampleSha256: hash(), expectedSha256: crypto.createHash('sha256').update(initial).digest('hex'), phase });
    }
  });
  pi.on('session_start', async (_e: any, ctx: any) => {
    log('session_start', { cwd: ctx.cwd, trusted: ctx.isProjectTrusted(), initialSha256: hash(), node: process.version });
    if (fs.realpathSync(ctx.cwd) !== fs.realpathSync(root) || !ctx.isProjectTrusted()) { log('blocked', 'wrong cwd or untrusted'); return; }
    setTimeout(async () => {
      try {
        const model = ctx.modelRegistry.find('ds6faux', 'ds6-model');
        if (!model) { log('blocked', 'faux unavailable'); return; }
        const ok = await pi.setModel(model);
        log('model_selected', { ok });
        if (ok === true) pi.sendUserMessage('Run DS6 fixed-candidate lens matrix.');
      } catch (e: any) { log('error', e.stack ?? String(e)); }
    }, 6000);
  });
}
