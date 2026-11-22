// W4 P-S：工具参数校验 1.3.0 vs 1.5.0 成对实测（无模型、无网络）。
// 1.5.0 的 validateToolArguments 已改为 pi-schema compile(parse, coerce)（见报告差异节）；
// 本探针按 W0-F P-S 固定输入记录两版实际接受/拒绝与错误句式，不锁定旧 TypeBox 句式。
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { BASE, mkdirp } from './lib.mjs';

const outDir = path.join(BASE, 'probes', 'out');
mkdirp(outDir);

const v15 = path.join(BASE, 'engine', 'pi-apk', 'node_modules', '@earendil-works', 'pi-ai');
const v13 = path.join(BASE, 'engine130', 'pi-apk', 'node_modules', '@earendil-works', 'pi-ai');
const readVer = (p) => JSON.parse(fs.readFileSync(path.join(p, 'package.json'), 'utf8')).version;

const load15 = await import(pathToFileURL(path.join(v15, 'dist', 'index.js')).href);
const load13 = await import(pathToFileURL(path.join(v13, 'dist', 'index.js')).href);
const fns = {
  '1.5.0': load15.validateToolArguments,
  '1.3.0': load13.validateToolArguments,
};

const tool = {
  name: 'probe_echo', description: 'local echo',
  parameters: {
    type: 'object',
    properties: {
      s: { type: 'string' }, n: { type: 'integer' },
      a: { type: 'array', items: { type: 'string' } }, b: { type: 'boolean' },
      optional: { type: 'string' },
    },
    required: ['s', 'n', 'a', 'b'],
  },
};

const nestedTool = {
  name: 'probe_nested', description: 'nested/union/dangling/extra',
  parameters: {
    type: 'object',
    properties: {
      obj: { type: 'object', properties: { x: { type: 'string' } }, required: ['x'], additionalProperties: false },
      u: { type: ['string', 'integer'] },
      e: { $ref: '#/$defs/missing' },
      extraAllowed: { type: 'string' },
    },
    required: ['obj', 'u'],
    additionalProperties: false,
  },
};

function attempt(fn, t, args, id) {
  try {
    const value = fn(t, { type: 'toolCall', id, name: t.name, arguments: args });
    return { ok: true, value };
  } catch (e) {
    return { ok: false, error: String(e && e.message ? e.message : e) };
  }
}

const cases = [
  { id: 's1', label: 'coerce/optional-null', tool, args: { s: null, n: '3.5', a: 'x', b: 'true', optional: null } },
  { id: 's2', label: 'missing-required', tool, args: {} },
  { id: 's3', label: 'integer-reject', tool, args: { s: 'a', n: 'abc', a: [], b: true } },
  { id: 's4', label: 'extra-field-not-in-schema', tool, args: { s: 'a', n: 1, a: [], b: true, surprise: 1 } },
  { id: 's5', label: 'nested-ok+union-string', tool: nestedTool, args: { obj: { x: 'a' }, u: 'q', e: 'r' } },
  { id: 's6', label: 'nested-extra-prop', tool: nestedTool, args: { obj: { x: 'a', y: 2 }, u: 3 } },
  { id: 's7', label: 'union-bad-type', tool: nestedTool, args: { obj: { x: 'a' }, u: true } },
  { id: 's8', label: 'dangling-ref-value', tool: nestedTool, args: { obj: { x: 'a' }, u: 2, e: { any: 1 } } },
  { id: 's9', label: 'argumentsError-path', tool, args: { s: 'a', n: 1, a: [], b: true }, argumentsError: 'streamed args parse error' },
];

const result = { probe: 'P-S', piAi15: readVer(v15), piAi13: readVer(v13), cases: [], sameAcrossVersions: 0, differ: [] };
for (const c of cases) {
  const per = {};
  for (const [ver, fn] of Object.entries(fns)) {
    if (typeof fn !== 'function') { per[ver] = { unavailable: true }; continue; }
    try {
      const tc = { type: 'toolCall', id: c.id, name: c.tool.name, arguments: { ...c.args } };
      if (c.argumentsError) tc.argumentsError = c.argumentsError;
      per[ver] = { ok: true, value: fn(c.tool, tc) };
    } catch (e) {
      per[ver] = { ok: false, error: String(e && e.message ? e.message : e) };
    }
  }
  const eq = JSON.stringify(per['1.5.0']) === JSON.stringify(per['1.3.0']);
  if (eq) result.sameAcrossVersions++;
  else result.differ.push(c.label);
  result.cases.push({ id: c.id, label: c.label, args: c.args, perVersion: per, identical: eq });
}
fs.writeFileSync(path.join(outDir, 'p-s.json'), JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));
