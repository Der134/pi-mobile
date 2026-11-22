// DS6-R1 fresh-session fixture. Three sequential processes share the same controlled
// project and PI_LENS_HOME so defer (session-only) and suppress (inline comment) can be told
// apart across real process restarts. Requires DS6_RUN_ID / DS6_PROJECT_ROOT / DS6_FRESH_STAGE.
import fs from 'node:fs';
import crypto from 'node:crypto';
import { createFauxCore, fauxAssistantMessage, fauxToolCall } from '@earendil-works/pi-ai';

const root = process.env.DS6_PROJECT_ROOT || process.cwd();
const readFile = (name) => {
  try { return fs.readFileSync(root + '/' + name, 'utf8').trim(); } catch { return ''; }
};
const runId = process.env.DS6_RUN_ID || readFile('run-id.txt');
const nonce = process.env.DS6_RUN_NONCE || readFile('run-nonce.txt');
if (!runId || !nonce) {
  console.error('DS6 run id/nonce missing (env or ' + root + '/run-id.txt); refusing to write unbound events');
  process.exit(3);
}
const sample = root + '/sample.ts';
const eventsPath = root + '/device-events.jsonl';
let seq = 0;
const log = (type, data) => fs.appendFileSync(eventsPath, JSON.stringify({ run_id: runId, nonce, seq: ++seq, at: Date.now(), type, data }) + '\n');
const sha = () => crypto.createHash('sha256').update(fs.readFileSync(sample)).digest('hex');
const initialSha = crypto.createHash('sha256').update(fs.readFileSync(root + '/sample.initial.ts')).digest('hex');
const call = (name, args) => fauxAssistantMessage([fauxToolCall(name, args)], { stopReason: 'toolUse' });

export default function (pi) {
  let phase = 0;
  let identity = null;
  let callId = 0;
  let lastSha = sha();
  let activated = [];
  const faux = createFauxCore({ provider: 'ds6faux', api: 'ds6faux', models: [{ id: 'ds6-model', name: 'DS6 Faux' }], tokensPerSecond: 100000 });
  pi.registerProvider('ds6faux', {
    name: 'DS6 Faux', baseUrl: 'http://127.0.0.1:0', apiKey: 'dummy', api: faux.api,
    models: faux.models.map((m) => ({ id: m.id, name: m.name, api: faux.api, reasoning: false, input: ['text'], cost: m.cost, contextWindow: m.contextWindow, maxTokens: m.maxTokens })),
    streamSimple: faux.streamSimple,
  });
  const set = (calls) => faux.setResponses([...calls, fauxAssistantMessage('DS6 fresh phase complete.')]);
  set([call('pi_lens_activate_tools', { tools: ['lens_diagnostics', 'lens_diagnostic_mark'] }), call('lens_diagnostics', { paths: ['sample.ts'], mode: 'full' })]);
  log('fixture_start', { pid: process.pid, cwd: process.cwd(), trusted: false, node: process.version, mode: 'fresh-' + stage, initialSha256: initialSha, startSha256: lastSha });
  pi.on('tool_result', async (event) => {
    const text = (event.content || []).map((x) => x.text ?? '').join('\n');
    const after = sha();
    if (event.toolName === 'pi_lens_activate_tools') {
      const names = text.match(/(?:^|\s)((?:pi_lens_|ast_grep_|lsp_|lens_|symbol_|module_|project_|read_|effective_)[a-z_]+)/g) || [];
      activated = [...new Set(names.map((n) => n.trim()))];
    }
    log('tool_result', {
      toolName: event.toolName, callId: ++callId, isError: event.isError === true,
      contentText: text.slice(0, 20000), details: event.details ?? null, input: event.input ?? null,
      apply: event.input?.apply === true ? true : event.input?.apply === false ? false : null,
      confirmed: Number(event.details?.lspFilesConfirmed ?? 0), activatedTools: activated,
      shaBefore: lastSha, shaAfter: after, sampleSha256: after,
    });
    if (event.toolName === 'lens_diagnostics') {
      const lines = text.split('\n');
      const i = lines.findIndex((x) => x.includes('[typescript:6133]'));
      if (i >= 0) {
        const match = lines[i].match(/L([0-9]+): (.*) \[([^:\]]+):([^\]]+)\]/);
        const header = lines.slice(0, i).reverse().find((x) => /^\S+\s+.*cwd=/.test(x));
        const file = header?.match(/^(\S+)\s+/)?.[1];
        if (match && file && (event.details?.lspFilesConfirmed ?? 0) > 0 && match[3] === 'typescript' && match[4] === '6133') {
          identity = { path: file, line: Number(match[1]), message: match[2], rule: match[3] + ':' + match[4], tool: 'lsp' };
          log('identity', { confirmed: event.details.lspFilesConfirmed, identity, text: lines[i] });
        }
      }
    }
    if (event.toolName === 'lens_diagnostic_mark') {
      const kind = event.input?.disposition;
      const commentInserted = after !== lastSha && fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore');
      log('disposition', { kind, isError: event.isError === true, shaBefore: lastSha, shaAfter: after, commentInserted });
    }
    lastSha = after;
  });
  pi.on('agent_end', async () => {
    log('phase_end', { phase, sampleSha256: sha(), stage });
    if (phase === 0) {
      phase = 1;
      if (stage === 'defer') {
        if (!identity) { log('blocked', { reason: 'no confirmed TS6133 identity to defer' }); }
        else set([call('lens_diagnostic_mark', { ...identity, disposition: 'defer' })]);
        setTimeout(() => pi.sendUserMessage('Defer the confirmed diagnostic for this session only.'), 2000);
      } else if (stage === 'observe') {
        if (!identity) { log('blocked', { reason: 'defer did not leave a real diagnostic to re-observe' }); }
        else set([call('lens_diagnostic_mark', { ...identity, disposition: 'suppress' })]);
        setTimeout(() => pi.sendUserMessage('Suppress the re-observed diagnostic.'), 2000);
      } else {
        log('file_state', { sampleSha256: sha(), commentPresent: fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore') });
        fs.writeFileSync(sample, fs.readFileSync(root + '/sample.initial.ts'));
        log('restored', { sha256: sha(), expectedSha256: initialSha });
        phase = 2;
        setTimeout(() => pi.sendUserMessage('Restore the controlled sample.'), 2000);
      }
    } else if (phase === 1) {
      phase = 2;
      if (stage === 'verify') {
        set([]);
      } else {
        log('file_state', { sampleSha256: sha(), commentPresent: fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore') });
        set([]);
      }
      setTimeout(() => pi.sendUserMessage('Record final fixture state.'), 1500);
    } else {
      log('file_state', { sampleSha256: sha(), commentPresent: fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore') });
      log('fixture_final', { stage, sampleSha256: sha(), expectedSha256: initialSha, commentPresent: fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore') });
    }
  });
  pi.on('session_start', async (_event, ctx) => {
    log('session_start', { pid: process.pid, cwd: ctx.cwd, trusted: ctx.isProjectTrusted(), piLensHome: process.env.PI_LENS_HOME ?? null, workspace: root, stage });
    if (fs.realpathSync(ctx.cwd) !== fs.realpathSync(root) || !ctx.isProjectTrusted()) {
      log('blocked', { reason: 'wrong cwd or untrusted project', cwd: ctx.cwd });
      return;
    }
    setTimeout(async () => {
      try {
        const model = ctx.modelRegistry.find('ds6faux', 'ds6-model');
        if (!model) { log('blocked', { reason: 'faux model unavailable' }); return; }
        const ok = await pi.setModel(model);
        log('model_selected', { ok });
        if (ok === true) pi.sendUserMessage('Run DS6 fresh-session stage ' + stage + '.');
      } catch (error) {
        log('error', { message: error?.stack ?? String(error) });
      }
    }, 6000);
  });
}
