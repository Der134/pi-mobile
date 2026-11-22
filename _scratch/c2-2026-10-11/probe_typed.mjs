// C2 UNKNOWN#2 收口探针：类型化目录在多类型 provider 下是否真的能拿到 classifier？
// 机制验证（零成本、离线、无网络、无模型调用）：自建一个「chat + classifier 混装」provider，
// 看 ① getModelsOfType('classifier') 是否返回分类器 ② 非限定 getModels() 是否只剩 chat。
import { createModels, createProvider } from 'file:///F:/workspace/pi-mobile/_scratch/pi110-2026-10-11/smoke/pi-apk/node_modules/@earendil-works/pi-ai/dist/index.js';

const provider = createProvider({
  id: 'probe-provider',
  name: 'probe',
  auth: { type: 'api_key' },
  models: [
    { type: 'chat', id: 'probe-chat', name: 'Probe Chat', api: 'probe-chat-api', provider: 'probe-provider', baseUrl: 'http://127.0.0.1:1', contextWindow: 1000 },
    { type: 'classifier', id: 'probe-classifier', name: 'Probe Classifier', api: 'llama-cpp-classify', provider: 'probe-provider', baseUrl: 'http://127.0.0.1:1', contextWindow: 2048 },
  ],
  api: { 'probe-chat-api': { stream: async function* () { /* 不调用 */ } } },
  classifiers: { 'llama-cpp-classify': { classify: async () => ({ ok: true }) } },
});

const models = createModels();
models.setProvider(provider);
const out = [];
const safe = (label, fn) => {
  try {
    const r = fn();
    const arr = Array.isArray(r) ? r : [r];
    out.push(`${label} => ${arr.length} ${JSON.stringify(arr.map((m) => (m ? `${m.type ?? '?'}:${m.id}` : String(m))))}`);
  } catch (e) {
    out.push(`${label} => ERROR ${e?.message ?? e}`);
  }
};
safe("getModels() [chat-only]", () => models.getModels('probe-provider'));
safe("getModelsOfType('chat')", () => models.getModelsOfType('chat', 'probe-provider'));
safe("getModelsOfType('classifier')", () => models.getModelsOfType('classifier', 'probe-provider'));
safe("getModelOfType('classifier','probe-provider','probe-classifier')", () => models.getModelOfType('classifier', 'probe-provider', 'probe-classifier'));
safe("getModel('probe-provider','probe-classifier') [非限定]", () => models.getModel('probe-provider', 'probe-classifier'));
console.log(out.join('\n'));
