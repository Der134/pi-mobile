import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;

// 受控本地 HTTP 端点（loopback；无外网）
const server = http.createServer((req, res) => {
  if (req.url === "/page.html") {
    res.writeHead(200, { "content-type": "text/html; charset=utf-8" });
    res.end("<html><head><title>W4 Local Page</title></head><body><main><h1>W4-LOCAL-HEADING-7f3a</h1><p>The controlled local content marker is W4-LOCAL-CONTENT-7f3a.</p><p>Second paragraph for readability extraction.</p></main></body></html>");
  } else if (req.url === "/redirect") {
    res.writeHead(302, { location: "/page.html" });
    res.end();
  } else {
    res.writeHead(404, { "content-type": "text/plain" });
    res.end("w4-not-found");
  }
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const port = server.address().port;
fs.writeFileSync(path.join(root, "logs", "p1-port.txt"), String(port));

// 只在测试配置中允许 loopback 目标（pi-web-access 的 ssrf.allowRanges，受控本地验证）
fs.writeFileSync(path.join(root, "agent", "web-search.json"), JSON.stringify({
  ssrf: { allowRanges: ["127.0.0.0/8"] },
}, null, 1));

const localUrl = `http://127.0.0.1:${port}/page.html`;
const localhostUrl = `http://localhost:${port}/page.html`;
const script = [
  { toolCall: { name: "fetch_content", arguments: { url: localUrl } } },
  { toolCall: { name: "fetch_content", arguments: { url: localhostUrl } } },
  { toolCall: { name: "web_search", arguments: { query: "w4 controlled probe", provider: "openai" } } },
  { text: "W4 web probe done." },
];
const s = beginSession({
  args: ["-e", path.join(root, "repro", "w1-faux.ts")],
  env: { W1_FAUX_SCRIPT: JSON.stringify(script) },
});
await s.sleep(1500);
const models = await s.request({ type: "get_available_models" }, 20000);
const set = await s.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const prompt = await s.request({ type: "prompt", message: "Fetch the local page, then the localhost page, then search." }, 30000);
await s.sleep(6000);
const settle = await s.waitFor((o) => o.type === "agent_settled", 20000);
const msgs = await s.request({ type: "get_messages" }, 20000);
const r = await s.finish(path.join(root, "logs", "p1-web-raw.json"));
server.close();
fs.writeFileSync(path.join(root, "logs", "p1-web-summary.json"), JSON.stringify({
  localUrl, localhostUrl, port,
  models: models?.data?.models?.map?.((m) => m.id) ?? null,
  setModel: set?.data ?? set?.type,
  prompt: prompt?.data ?? prompt?.type,
  settleType: settle?.type ?? null,
  messages: msgs?.data,
  exit: r.exit, stderr: r.stderr.slice(0, 3000),
}, null, 1));
console.log(JSON.stringify({ port, settle: settle?.type, exit: r.exit, stderrHead: r.stderr.slice(0, 500) }));
