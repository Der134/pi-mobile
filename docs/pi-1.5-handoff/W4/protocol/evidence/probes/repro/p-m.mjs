// W4 P-M：仅目录级（模型目录/选择/thinking），不证明请求参数、重试或 SDK 兼容。
import fs from 'node:fs';
import path from 'node:path';
import { BASE, startEngine, finish, mkdirp } from './lib.mjs';

const root = path.join(BASE, 'probes', 'p-m');
mkdirp(root);
const e = startEngine({ tag: 'pm', agent: path.join(root, 'agent'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
const st = await e.request({ type: 'get_state' }, 180000);
const models = await e.request({ type: 'get_available_models' }, 30000);
const setBad = await e.request({ type: 'set_model', provider: 'w4-no-such-provider', modelId: 'w4-no-such-model' }, 30000);
const thinkLow = await e.request({ type: 'set_thinking_level', level: 'low' }, 30000);
const stAfter = await e.request({ type: 'get_state' }, 30000);
const fin = await finish(e, path.join(root, 'p-m.json'));
const entries = models.success === true ? (models.data?.models ?? models.data ?? []) : [];
const result = {
  probe: 'P-M', scope: 'directory-level only (W0-F P-M)',
  startSuccess: st.success === true,
  getAvailableModels: { success: models.success, count: Array.isArray(entries) ? entries.length : null,
    sample: Array.isArray(entries) ? entries.slice(0, 3).map((m) => ({ provider: m.provider, id: m.id ?? m.modelId, api: m.api })) : models.error },
  setModelInvalid: { success: setBad.success, error: setBad.error ?? null },
  setThinkingLevelLow: { success: thinkLow.success, error: thinkLow.error ?? null, observed: stAfter.data?.thinkingLevel ?? null },
  exit: fin.exit,
  limits: ['只断言 chat 目录可读与选择/持久化入口；未证明请求参数、重试、SDK 兼容（W0-F P-M）', '无凭证，目录可能为空'],
};
fs.writeFileSync(path.join(BASE, 'probes', 'out', 'p-m.json'), JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));
