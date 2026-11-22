// W4 P-A：大工具参数（90KiB / 500KiB）经本地 faux provider（零计费）流式进入引擎，
// 断言最终参数结构等于输入、无 partialJson 泄漏、事件末帧顺序；App 侧卡片去重由
// chat_reducer 纯逻辑测试覆盖（本环境 Flutter 起不来，不以引擎帧冒充 UI 断言）。
import fs from 'node:fs';
import path from 'node:path';
import { BASE, startEngine, finish, mkdirp } from './lib.mjs';

const root = path.join(BASE, 'probes', 'p-a');
mkdirp(root);
const FAUX = path.join(BASE, 'probes', 'w1', 'w1-faux.ts');
const result = { probe: 'P-A', provider: 'local faux (w1faux, zero network/billing)', runs: [], errors: [] };

async function runSize(bytes, runIndex) {
  const dir = path.join(root, 'run-' + bytes + '-' + runIndex);
  const cwd = path.join(dir, 'cwd'); mkdirp(cwd);
  const bigPath = path.join(cwd, 'big.txt');
  const payload = 'x'.repeat(bytes);
  const script = [
    { toolCall: { name: 'write', arguments: { path: bigPath, content: payload } } },
    { text: 'P-A done' },
  ];
  const e = startEngine({ tag: 'pa' + bytes + '-' + runIndex, agent: path.join(dir, 'agent'), home: path.join(dir, 'home'), cwd,
    args: ['-e', FAUX], env: { W1_FAUX_SCRIPT: JSON.stringify(script) } });
  const t0 = Date.now();
  const ready = await e.request({ type: 'get_state' }, 180000);
  const models = await e.request({ type: 'get_available_models' }, 30000);
  const set = await e.request({ type: 'set_model', provider: 'w1faux', modelId: 'w1-model' }, 30000);
  const promptAt = Date.now();
  const prompt = await e.request({ type: 'prompt', message: 'P-A write big file' }, 30000);
  // 等 agent_settled 或 message_end(stopReason=stop)
  const t1 = Date.now();
  let settled = null;
  while (Date.now() - t1 < 120000) {
    const outs = e.transcript.filter((x) => x.dir === 'out');
    settled = outs.find((x) => x.obj.type === 'agent_settled') ?? null;
    if (settled) break;
    await e.sleep(100);
  }
  const elapsedMs = Date.now() - promptAt;
  const outs = e.transcript.filter((x) => x.dir === 'out').map((x) => x.obj);
  const frames = outs.filter((x) => x.type === 'message_update' || x.type === 'message_end' || x.type === 'tool_execution_start' || x.type === 'tool_execution_end' || x.type === 'agent_settled' || x.type === 'turn_end' || x.type === 'agent_end');
  const endTypes = outs.filter((x) => ['agent_settled', 'agent_end', 'turn_end', 'message_end'].includes(x.type)).map((x) => x.type);
  // 找 write 的最终工具参数/结果大小（message_end 里 toolcall / toolresult）
  let finalArgs = null, partialLeak = false, toolResultTexts = [];
  for (const o of outs) {
    const s = JSON.stringify(o);
    if (s.includes('partialJson')) partialLeak = true;
    const msg = o.message ?? o;
    const blocks = Array.isArray(msg?.content) ? msg.content : [];
    for (const b of blocks) {
      if (b && b.type === 'toolCall' && b.name === 'write') finalArgs = b.arguments;
      if (b && b.type === 'toolResult') toolResultTexts.push(b);
    }
  }
  const fileOk = fs.existsSync(bigPath) && fs.statSync(bigPath).size === bytes;
  const argsOk = finalArgs && typeof finalArgs.content === 'string' && finalArgs.content.length === bytes;
  const out = {
    bytes, runIndex, ready: ready.ok, modelsCount: models.data?.models?.length ?? null,
    setModel: set.success, promptSuccess: prompt.success, promptDisposition: prompt.data?.disposition ?? null,
    settled: settled != null, elapsedMs, fileOk, fileSize: fs.existsSync(bigPath) ? fs.statSync(bigPath).size : null,
    argsContentLength: finalArgs && typeof finalArgs.content === 'string' ? finalArgs.content.length : null,
    argsStructureOk: argsOk, partialJsonLeak: partialLeak,
    endFrameOrder: endTypes.slice(-8),
    toolResultCount: toolResultTexts.length,
    toolExecutionStart: frames.filter((x) => x.type === 'tool_execution_start').length,
    toolExecutionEnd: frames.filter((x) => x.type === 'tool_execution_end').length,
    messageUpdateCount: frames.filter((x) => x.type === 'message_update').length,
    stderr: e.getStderr().slice(0, 1000),
  };
  await finish(e, path.join(dir, 'run.json'), { out });
  result.runs.push(out);
  console.log(JSON.stringify(out));
}

for (const bytes of [90000, 500000]) {
  await runSize(bytes, 1);
}
fs.writeFileSync(path.join(BASE, 'probes', 'out', 'p-a.json'), JSON.stringify(result, null, 1));
console.log('P-A done');
