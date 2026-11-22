
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

export function runSession({ steps, args = [], env = {}, tag = "run", timeoutMs = 90000 }) {
  const root = process.env.W1_ROOT;
  const agent = path.join(root, "agent");
  const cwd = path.join(root, "cwd");
  const cli = process.env.W1_CLI;
  const nodeExe = process.env.W1_NODE;
  const fullEnv = { ...process.env, PI_CODING_AGENT_DIR: agent, ...env };
  delete fullEnv.W1_ROOT; delete fullEnv.W1_CLI; delete fullEnv.W1_NODE;
  const proc = spawn(nodeExe, [cli, "--mode", "rpc", "--no-session", "--offline", ...args], { cwd, env: fullEnv, stdio: ["pipe","pipe","pipe"] });
  const transcript = [];
  let buf = "";
  let stderr = "";
  const pending = new Map();
  proc.stdout.setEncoding("utf8");
  proc.stdout.on("data", (d) => {
    buf += d;
    let idx;
    while ((idx = buf.indexOf("\n")) >= 0) {
      const line = buf.slice(0, idx).replace(/\r$/, "");
      buf = buf.slice(idx + 1);
      if (!line.trim()) continue;
      let obj; try { obj = JSON.parse(line); } catch { obj = { _unparsed: line }; }
      transcript.push({ t: Date.now(), dir: "out", obj });
      if (obj.type === "response" && obj.id && pending.has(obj.id)) { const {resolve} = pending.get(obj.id); pending.delete(obj.id); resolve(obj); }
    }
  });
  proc.stderr.setEncoding("utf8");
  proc.stderr.on("data", (d) => { stderr += d; });
  const exited = new Promise((resolve) => proc.once("exit", (code, signal) => resolve({ code, signal })));
  const send = (obj) => { transcript.push({ t: Date.now(), dir: "in", obj }); proc.stdin.write(JSON.stringify(obj) + "\n"); };
  const nextId = (() => { let i = 0; return () => "req-" + (++i); })();
  function request(obj, timeout = timeoutMs) {
    const id = nextId();
    return new Promise((resolve) => {
      const timer = setTimeout(() => { pending.delete(id); resolve({ type: "timeout", id, _queued: obj }); }, timeout);
      pending.set(id, { resolve: (v) => { clearTimeout(timer); resolve(v); } });
      send({ id, ...obj });
    });
  }
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  async function run() {
    for (const step of steps) {
      if (step.wait) { await sleep(step.wait); continue; }
      if (step.request) {
        const resp = await request(step.request, step.timeout ?? timeoutMs);
        step._resp = resp;
        transcript.push({ t: Date.now(), dir: "note", obj: { step: step.name, resp } });
      } else if (step.send) { send(step.send); }
    }
  }
  return { proc, transcript, send, request, sleep, run, exited, getStderr: () => stderr, steps };
}
export async function finish(session, outPath) {
  try { session.proc.stdin.end(); } catch {}
  await session.sleep(800);
  if (!session.proc.killed) { try { session.proc.kill(); } catch {} }
  const ex = await Promise.race([session.exited, session.sleep(5000).then(()=>null)]);
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, JSON.stringify({ stderr: session.getStderr(), exit: ex, transcript: session.transcript }, null, 1));
  return { stderr: session.getStderr(), exit: ex, events: session.transcript.length };
}
