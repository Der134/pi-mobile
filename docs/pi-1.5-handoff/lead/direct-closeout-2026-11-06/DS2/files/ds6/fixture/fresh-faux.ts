// DS6-R2 fresh-session fixture. Three sequential App sessions (A defer, B observe+suppress,
// C verify) share the same controlled project and piHome while each run uses its own run id +
// nonce inside one series. DS6-R2 fixes the R1 init bug: stage is actually declared and read
// from DS6_FRESH_STAGE or <workspace>/fresh-stage.txt (the App cannot set engine env vars).
import fs from 'node:fs';
import crypto from 'node:crypto';
import os from 'node:os';
import path from 'node:path';
import { createFauxCore, fauxAssistantMessage, fauxToolCall } from '@earendil-works/pi-ai';

const root = process.env.DS6_PROJECT_ROOT || process.cwd();
const readFile = (name) => {
  try { return fs.readFileSync(root + '/' + name, 'utf8').trim(); } catch { return ''; }
};
const runId = process.env.DS6_RUN_ID || readFile('run-id.txt');
const nonce = process.env.DS6_RUN_NONCE || readFile('run-nonce.txt');
const seriesId = process.env.DS6_SERIES_ID || readFile('series-id.txt');
const stage = process.env.DS6_FRESH_STAGE || readFile('fresh-stage.txt');
if (!runId || !nonce) {
  console.error('DS6 run id/nonce missing (env or ' + root + '/run-id.txt); refusing to write unbound events');
  process.exit(3);
}
if (!['defer', 'observe', 'verify'].includes(stage)) {
  console.error('DS6 fresh stage missing/invalid (got ' + stage + '); refusing to guess A/B/C');
  process.exit(3);
}
const sample = root + '/sample.ts';
const eventsPath = root + '/device-events.jsonl';
let seq = 0;
const log = (type, data) => fs.appendFileSync(eventsPath, JSON.stringify({
  run_id: runId, nonce, series_id: seriesId || null, seq: ++seq, at: Date.now(), type, data,
}) + '\n');
const sha = () => crypto.createHash('sha256').update(fs.readFileSync(sample)).digest('hex');
const initialSha = crypto.createHash('sha256').update(fs.readFileSync(root + '/sample.initial.ts')).digest('hex');

function readProcIdentity() {
  const stat = fs.readFileSync('/proc/self/stat', 'utf8');
  const rparen = stat.lastIndexOf(')');
  const fields = stat.slice(rparen + 2).trim().split(/\s+/);
  const cmdline = fs.readFileSync('/proc/self/cmdline').toString('utf8').replace(/\u0000/g, ' ').trim();
  let uid = null;
  try {
    const status = fs.readFileSync('/proc/self/status', 'utf8');
    const line = status.split('\n').find((x) => x.startsWith('Uid:'));
    if (line) uid = line.split(/\s+/)[1];
  } catch { /* optional */ }
  return { source: 'proc', pid: process.pid, ppid: Number(fields[1]), starttime: fields[19], cmdline, uid };
}
function procIdentity() {
  try { return readProcIdentity(); } catch {
    const raw = process.env.DS6_PROC_IDENTITY;
    if (!raw) return { source: 'unavailable', pid: process.pid, ppid: null, starttime: null, cmdline: null, uid: null };
    return { source: 'harness-fallback', pid: process.pid, ...JSON.parse(raw) };
  }
}

const RULE_RE = /\[([A-Za-z0-9_]+):([0-9]+)\]/g;
const BLOCKING_RULE_CODES = new Set(['2304', '2322', '2339', '2345', '2349', '2451', '2554', '2739', '2740', '2741', '2769', '7031']);
const ADVISORY_RULE_CODES = new Set(['6133', '6192', '6196', '6198', '6199', '6385', '6387']);
function diagnosticCounts(text) {
  const blockingRules = [];
  const advisoryRules = [];
  for (const match of (text || '').matchAll(RULE_RE)) {
    const code = match[2];
    if (BLOCKING_RULE_CODES.has(code)) blockingRules.push(match[1].toLowerCase() + ':' + code);
    else if (ADVISORY_RULE_CODES.has(code)) advisoryRules.push(match[1].toLowerCase() + ':' + code);
  }
  return { blockingRules, advisoryRules, blockingCount: blockingRules.length, advisoryCount: advisoryRules.length };
}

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
  log('fixture_start', {
    ...procIdentity(), trusted: false, node: process.version, mode: 'fresh-' + stage,
    stage, seriesId: seriesId || null, initialSha256: initialSha, startSha256: lastSha,
  });
  pi.on('tool_result', async (event) => {
    const text = (event.content || []).map((x) => x.text ?? '').join('\n');
    const after = sha();
    const myCallId = ++callId;
    const counts = diagnosticCounts(text);
    const confirmed = Number(event.details?.lspFilesConfirmed ?? 0);
    if (event.toolName === 'pi_lens_activate_tools') {
      const names = text.match(/(?:^|\s)((?:pi_lens_|ast_grep_|lsp_|lens_|symbol_|module_|project_|read_|effective_)[a-z_]+)/g) || [];
      activated = [...new Set(names.map((n) => n.trim()))];
    }
    log('tool_result', {
      toolName: event.toolName, callId: myCallId, isError: event.isError === true,
      contentText: text.slice(0, 20000), details: event.details ?? null, input: event.input ?? null,
      apply: event.input?.apply === true ? true : event.input?.apply === false ? false : null,
      confirmed, blockingCount: counts.blockingCount, advisoryCount: counts.advisoryCount,
      blockingRules: counts.blockingRules, advisoryRules: counts.advisoryRules,
      activatedTools: activated, shaBefore: lastSha, shaAfter: after, sampleSha256: after,
    });
    if (event.toolName === 'lens_diagnostics') {
      const lines = text.split('\n');
      const i = lines.findIndex((x) => x.includes('[typescript:6133]'));
      if (i >= 0) {
        const match = lines[i].match(/L([0-9]+): (.*) \[([^:\]]+):([^\]]+)\]/);
        const header = lines.slice(0, i).reverse().find((x) => /^\S+\s+.*cwd=/.test(x));
        const file = header?.match(/^(\S+)\s+/)?.[1];
        if (match && file && confirmed > 0 && match[3] === 'typescript' && match[4] === '6133') {
          identity = { path: file, line: Number(match[1]), message: match[2], rule: match[3] + ':' + match[4], tool: 'lsp' };
          log('identity', { callId: myCallId, confirmed, identity, text: lines[i] });
        }
      }
    }
    if (event.toolName === 'lens_diagnostic_mark') {
      const kind = event.input?.disposition;
      const commentInserted = after !== lastSha && fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore');
      log('disposition', { callId: myCallId, kind, isError: event.isError === true, shaBefore: lastSha, shaAfter: after, commentInserted });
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
        log('file_state', { sampleSha256: sha(), commentPresent: fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore'), stage });
        fs.writeFileSync(sample, fs.readFileSync(root + '/sample.initial.ts'));
        log('restored', { sha256: sha(), expectedSha256: initialSha, stage });
        phase = 2;
        setTimeout(() => pi.sendUserMessage('Restore the controlled sample.'), 2000);
      }
    } else if (phase === 1) {
      phase = 2;
      log('file_state', { sampleSha256: sha(), commentPresent: fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore'), stage });
      set([]);
      setTimeout(() => pi.sendUserMessage('Record final fixture state.'), 1500);
    } else {
      log('file_state', { sampleSha256: sha(), commentPresent: fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore'), stage });
      log('fixture_final', { stage, sampleSha256: sha(), expectedSha256: initialSha, commentPresent: fs.readFileSync(sample, 'utf8').includes('pi-lens-ignore') });
    }
  });
  pi.on('session_start', async (_event, ctx) => {
    log('session_start', { pid: process.pid, cwd: ctx.cwd, trusted: ctx.isProjectTrusted(), piLensHome: process.env.PI_LENS_HOME?.trim() ? path.resolve(process.env.PI_LENS_HOME.trim()) : path.join(os.homedir(), '.pi-lens'), workspace: root, stage });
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
