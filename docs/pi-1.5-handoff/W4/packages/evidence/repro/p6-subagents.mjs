import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const tmpDir = path.join(root, "tmp");
fs.mkdirSync(tmpDir, { recursive: true });
const envTmp = { TMP: tmpDir, TEMP: tmpDir, TMPDIR: tmpDir };
const extract = (raw) => raw.transcript.filter((e) => e.obj?.type === "tool_execution_end").map((e) => ({
  toolName: e.obj.toolName, isError: e.obj.isError,
  content: (e.obj.result?.content ?? []).map((c) => c.text ?? "[" + c.type + "]").join("\n").slice(0, 2200),
  details: JSON.stringify(e.obj.result?.details ?? {}).slice(0, 900),
}));

// ---- A. 前台委派（本地 faux 响应，零计费）----
const scriptA = [
  { toolCall: { name: "subagent", arguments: { agent: "scout", task: "Reply with exactly W4-CHILD-OK and nothing else." } } },
  { text: "W4-CHILD-OK" },
  { text: "parent done" },
];
const a = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { ...envTmp, W1_FAUX_SCRIPT: JSON.stringify(scriptA) } });
await a.sleep(1600);
await a.request({ type: "get_available_models" }, 20000);
await a.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const aPrompt = await a.request({ type: "prompt", message: "Delegate to scout: reply W4-CHILD-OK." }, 20000);
await a.sleep(22000);
const aSettle = await a.waitFor((o) => o.type === "agent_settled", 30000);
await a.finish(path.join(root, "logs", "p6a-subagent-fg-raw.json"));
const rawA = JSON.parse(fs.readFileSync(path.join(root, "logs", "p6a-subagent-fg-raw.json"), "utf8"));

// ---- B. 后台 spawn（async:true；本地 faux；TMP 隔离到工作区）----
const scriptB = [
  { toolCall: { name: "subagent", arguments: { agent: "scout", task: "Background probe: reply OK", async: true } } },
  { text: "parent queued" },
];
const b = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { ...envTmp, W1_FAUX_SCRIPT: JSON.stringify(scriptB) } });
await b.sleep(1600);
await b.request({ type: "get_available_models" }, 20000);
await b.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const bPrompt = await b.request({ type: "prompt", message: "Spawn scout in the background." }, 20000);
await b.sleep(14000);
const asyncFrames = b.transcript.filter((e) => e.dir === "out" && e.obj?.type === "extension_ui_request" && e.obj.method === "setWidget" && String(e.obj.widgetKey ?? "").includes("subagent-async")).map((e) => e.obj);
// 停止后台运行
const stop = await b.request({ type: "prompt", message: "/subagents-stop" }, 20000);
await b.sleep(4000);
const stopNotify = b.transcript.filter((e) => e.dir === "out" && e.obj?.type === "extension_ui_request" && e.obj.method === "notify").map((e) => e.obj.message);
await b.finish(path.join(root, "logs", "p6b-subagent-bg-raw.json"));
const rawB = JSON.parse(fs.readFileSync(path.join(root, "logs", "p6b-subagent-bg-raw.json"), "utf8"));

// 收集 run 目录与文件（真实 0.84 产物格式）
const runs = [];
function walkTmp(dir) {
  if (!fs.existsSync(dir)) return;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walkTmp(p);
    else if (/subagent-log-|process-terminal\.json|output-0\.log|.*\.json$/.test(e.name)) {
      try { runs.push({ path: p.replaceAll("\\", "/"), size: fs.statSync(p).size, head: fs.readFileSync(p, "utf8").slice(0, 1200) }); } catch {}
    }
  }
}
walkTmp(tmpDir);
const scripts = {
  nodeExecutable: fs.readFileSync(path.join(root, "agent/npm/node_modules/pi-subagents/src/shared/node-executable.js"), "utf8").slice(0, 1200),
  asyncSnapshot: fs.readFileSync(path.join(root, "agent/npm/node_modules/pi-subagents/src/runs/background/async-status-snapshot.js"), "utf8").slice(0, 1200),
};
const out = {
  foreground: { prompt: aPrompt?.data ?? aPrompt?.type, settle: aSettle?.type ?? null, toolResults: extract(rawA), asyncFrames: rawA.transcript.filter(e=>e.dir==="out"&&e.obj?.type==="extension_ui_request"&&e.obj.method==="setWidget").map(e=>({key:e.obj.widgetKey,hasLines:Array.isArray(e.obj.widgetLines)})) },
  background: { prompt: bPrompt?.data ?? bPrompt?.type, stopDisposition: stop?.data?.disposition ?? stop?.type, asyncFrames, stopNotify, toolResults: extract(rawB), runArtifacts: runs.slice(0, 40) },
  sourceExcerpts: scripts,
};
fs.writeFileSync(path.join(root, "logs", "p6-subagents-summary.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify({
  fg: out.foreground.toolResults.map(r=>({t:r.toolName,e:r.isError,len:r.content.length, details:r.details.slice(0,200)})),
  fgSettle: out.foreground.settle,
  bgFrames: asyncFrames.length,
  bgStop: out.background.stopDisposition,
  bgNotify: out.background.stopNotify.slice(0,6),
  artifacts: runs.length,
  artifactsSample: runs.slice(0,6).map(r=>({p:r.path, s:r.size})),
}));
