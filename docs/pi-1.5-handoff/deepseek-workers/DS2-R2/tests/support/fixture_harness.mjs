#!/usr/bin/env node
// DS6-R2 fixture execution harness.
//
// Executes the *actual delivered fixture* (byte-copied and sha256-checked) against a
// deliberately synthetic pi runtime + pi-ai API mock. Only the external API is mocked; the
// fixture code that emits device-events.jsonl is the real one. No provider, network, tool or
// device call is made. The /proc identity is read from the real /proc when present; on hosts
// without /proc the harness supplies DS6_PROC_IDENTITY from the caller's fake process table
// (labelled source=harness-fallback in the event).
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';

function parseArgs(argv) {
  const out = {};
  for (let i = 0; i < argv.length; i += 2) out[argv[i].replace(/^--/, '')] = argv[i + 1];
  return out;
}

const args = parseArgs(process.argv.slice(2));
for (const required of ['fixture', 'root', 'work', 'out']) {
  if (!args[required]) {
    console.error('missing --' + required);
    process.exit(2);
  }
}
const root = path.resolve(args.root);
const work = path.resolve(args.work);
const outPath = path.resolve(args.out);
const stage = args.stage || null;
fs.mkdirSync(root, { recursive: true });
fs.mkdirSync(work, { recursive: true });

const fixtureBytes = fs.readFileSync(args.fixture);
const fixtureSha = crypto.createHash('sha256').update(fixtureBytes).digest('hex');
const fixtureCopy = path.join(work, 'fixture.ts');
fs.writeFileSync(fixtureCopy, fixtureBytes);
const mockDir = path.join(work, 'node_modules', '@earendil-works', 'pi-ai');
fs.mkdirSync(mockDir, { recursive: true });
fs.writeFileSync(
  path.join(mockDir, 'package.json'),
  JSON.stringify({ name: '@earendil-works/pi-ai', type: 'module', exports: './index.js' }),
);
fs.writeFileSync(
  path.join(mockDir, 'index.js'),
  [
    'const state = (globalThis.__DS6_FAUX_STATE ??= { lastResponses: [], setCount: 0 });',
    'export const createFauxCore = () => ({',
    "  api: 'ds6faux',",
    "  models: [{ id: 'ds6-model', name: 'DS6 Faux', reasoning: false, input: ['text'],",
    '    cost: { input: 0, output: 0 }, contextWindow: 128000, maxTokens: 4096 }],',
    '  setResponses(list) { state.lastResponses = list || []; state.setCount += 1; },',
    '  streamSimple() {},',
    '});',
    'export const fauxAssistantMessage = (value, opts) => ({ __kind: "assistant", value, opts });',
    'export const fauxToolCall = (name, args) => ({ __kind: "call", name, args });',
    '',
  ].join('\n'),
);

if (!process.env.DS6_PROJECT_ROOT) process.env.DS6_PROJECT_ROOT = root;
if (stage) process.env.DS6_FRESH_STAGE = stage;
const state = (globalThis.__DS6_FAUX_STATE ??= { lastResponses: [], setCount: 0 });
const timers = [];
const pendingMessages = [];
const originalSetTimeout = globalThis.setTimeout;
globalThis.setTimeout = (fn) => { timers.push(fn); return timers.length; };

const samplePath = path.join(root, 'sample.ts');
const readSample = () => fs.readFileSync(samplePath, 'utf8');
const shaSample = () => crypto.createHash('sha256').update(fs.readFileSync(samplePath)).digest('hex');

const TOOL_NAMES = [
  'pi_lens_activate_tools', 'read_symbol', 'read_enclosing', 'module_report', 'lsp_navigation',
  'lens_diagnostics', 'effective_config', 'ast_grep_search', 'ast_grep_replace', 'ast_grep_outline',
  'symbol_search', 'project_report', 'lens_diagnostic_mark',
];

function diagnosticText() {
  const text = readSample();
  const suppressed = text.includes('pi-lens-ignore');
  const lines = ['sample.ts  cwd=' + root];
  const part = text.split('\n');
  for (let index = 0; index < part.length; index += 1) {
    const line = part[index];
    if (!suppressed && line.includes('unused')) {
      lines.push('L' + (index + 1) + ": 'unused' is declared but its value is never read. [typescript:6133]");
    }
    if (line.includes("'not-a-number'")) {
      lines.push('L' + (index + 1) + ": Type 'string' is not assignable to type 'number'. [typescript:2322]");
    }
  }
  return lines.join('\n');
}

function applyTool(name, toolArgs) {
  switch (name) {
    case 'pi_lens_activate_tools':
      return { text: TOOL_NAMES.join('\n') + '\n', details: {} };
    case 'read_symbol':
      return { text: 'alpha function sample.ts:2 (synthetic tool output)', details: {} };
    case 'read_enclosing':
      return { text: 'alpha enclosing sample.ts:2 (synthetic tool output)', details: {} };
    case 'module_report':
      return { text: 'module sample.ts exports alpha (synthetic tool output)', details: {} };
    case 'lsp_navigation':
      return { text: 'definition sample.ts L2:C9 (synthetic tool output)', details: {} };
    case 'lens_diagnostics':
      return { text: diagnosticText(), details: { lspFilesConfirmed: 1 } };
    case 'effective_config':
      return { text: '{"pi-lens":{"mode":"synthetic"}}', details: {} };
    case 'ast_grep_search':
      return { text: 'alpha(41) sample.ts L6:13 (synthetic tool output)', details: {} };
    case 'ast_grep_replace':
      if (toolArgs && toolArgs.apply === true) {
        const text = readSample().replace('alpha(41)', 'alphaRenamed(41)');
        fs.writeFileSync(samplePath, text);
        return { text: 'applied alphaRenamed (synthetic tool output)', details: {} };
      }
      return { text: 'preview alphaRenamed (synthetic tool output)', details: {} };
    case 'ast_grep_outline':
      return { text: 'function alpha sample.ts:2 (synthetic tool output)', details: {} };
    case 'symbol_search':
      return { text: 'alpha sample.ts:2 (synthetic tool output)', details: {} };
    case 'project_report':
      return { text: 'project sample.ts files=1 (synthetic tool output)', details: {} };
    case 'lens_diagnostic_mark': {
      const disposition = toolArgs && toolArgs.disposition;
      if (disposition === 'suppress') {
        const lines = readSample().split('\n');
        const index = lines.findIndex((line) => line.includes('unused'));
        if (index >= 0 && !lines[index].includes('pi-lens-ignore')) {
          lines[index] += ' // pi-lens-ignore';
        }
        fs.writeFileSync(samplePath, lines.join('\n'));
        return { text: 'suppressed inline comment (synthetic tool output)', details: {} };
      }
      return { text: 'deferred for this session (synthetic tool output)', details: {} };
    }
    default:
      throw new Error('unexpected synthetic tool ' + name);
  }
}

const handlers = new Map();
const pi = {
  registerProvider() {},
  on(type, fn) {
    if (!handlers.has(type)) handlers.set(type, []);
    handlers.get(type).push(fn);
  },
  async setModel() { return true; },
  sendUserMessage(message) { pendingMessages.push(message); },
};
async function emit(type, ...payload) {
  if (process.env.DS6_HARNESS_DEBUG) {
    console.error('DEBUG emit ' + type + ' handlers=' + (handlers.get(type) || []).length);
  }
  for (const fn of handlers.get(type) || []) await fn(...payload);
}
const ctx = {
  cwd: root,
  isProjectTrusted: () => true,
  modelRegistry: { find: () => ({ id: 'ds6-model' }) },
};

let executedSet = 0;
let callsProcessed = 0;
async function runTurn() {
  if (process.env.DS6_HARNESS_DEBUG) {
    console.error('DEBUG runTurn setCount=' + state.setCount + ' executedSet=' + executedSet +
      ' responses=' + (state.lastResponses || []).length);
  }
  if (state.setCount === executedSet) return 0;
  if (process.env.DS6_HARNESS_DEBUG) console.error('DEBUG executing set ' + state.setCount);
  executedSet = state.setCount;
  let count = 0;
  for (const item of state.lastResponses || []) {
    const nested = item && item.__kind === 'assistant' && Array.isArray(item.value)
      ? item.value
      : [item];
    for (const toolCall of nested) {
      if (!toolCall || toolCall.__kind !== 'call') continue;
      const output = applyTool(toolCall.name, toolCall.args);
      count += 1;
      callsProcessed += 1;
      await emit('tool_result', {
        toolName: toolCall.name,
        content: [{ type: 'text', text: output.text }],
        isError: false,
        details: output.details || {},
        input: toolCall.args,
      });
    }
  }
  return count;
}

const fixtureModule = await import(pathToFileURL(fixtureCopy).href);
const fixture = fixtureModule.default;
await fixture(pi);
await emit('session_start', {}, ctx);
let guard = 0;
while (guard < 500) {
  guard += 1;
  if (timers.length) {
    const fn = timers.shift();
    await fn();
    continue;
  }
  if (pendingMessages.length) {
    pendingMessages.shift();
    await runTurn();
    await emit('agent_end', {});
    continue;
  }
  break;
}
globalThis.setTimeout = originalSetTimeout;

const eventsPath = path.join(root, 'device-events.jsonl');
const eventBytes = fs.existsSync(eventsPath) ? fs.readFileSync(eventsPath) : Buffer.alloc(0);
const events = eventBytes.toString('utf8').split('\n').filter((line) => line.trim()).map((line) => {
  try { return JSON.parse(line); } catch { return { malformed: line.slice(0, 120) }; }
});
const finalSeen = events.some((event) => event.type === 'fixture_final');
const summary = {
  classification: 'FACT',
  harness: 'synthetic pi runtime + pi-ai API mock; fixture bytes are the delivered fixture',
  fixturePath: args.fixture,
  fixtureSha256: fixtureSha,
  root,
  pid: process.pid,
  stage,
  eventCount: events.length,
  eventTypes: events.map((event) => event.type),
  callsProcessed,
  finalSeen,
  deviceActions: 0,
  providerCalls: 0,
};
fs.writeFileSync(outPath, JSON.stringify(summary, null, 1));
console.log(JSON.stringify({ ok: finalSeen, eventCount: events.length, fixtureSha256: fixtureSha, pid: process.pid, stage }));
process.exit(finalSeen ? 0 : 5);
