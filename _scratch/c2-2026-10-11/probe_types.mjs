// C2 UNKNOWN#2 取证：pi 1.1.0 的**类型化目录**里到底有没有 classifier 条目、哪些 provider 有。
// 零成本、离线：只读同步目录（getModelsOfType），不发网络请求、不调模型。
// 目标树 = 随包资产解出的同一份（_scratch/pi110-2026-10-11/smoke/pi-apk）。
import { createModels } from 'file:///F:/workspace/pi-mobile/_scratch/pi110-2026-10-11/smoke/pi-apk/node_modules/@earendil-works/pi-ai/dist/index.js';

const models = createModels();
const out = [];
for (const t of ['chat', 'image', 'classifier']) {
  let list = [];
  try {
    list = models.getModelsOfType(t) ?? [];
  } catch (e) {
    out.push(`type=${t} ERROR ${e?.message ?? e}`);
    continue;
  }
  const byProvider = {};
  for (const m of list) byProvider[m.provider] = (byProvider[m.provider] ?? 0) + 1;
  out.push(`type=${t} total=${list.length} providers=${JSON.stringify(byProvider)}`);
  if (t === 'classifier') {
    for (const m of list) out.push(`  classifier: ${m.provider}/${m.id} api=${m.api} ctx=${m.contextWindow}`);
  }
}
console.log(out.join('\n'));
