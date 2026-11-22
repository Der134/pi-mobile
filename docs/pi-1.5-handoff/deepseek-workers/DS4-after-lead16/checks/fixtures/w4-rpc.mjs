// W4 隔离 RPC 测试夹具（基于 W1 lead/W1-corrections/reproduction/rpc-lib.mjs 改写）
// 改动点：W4_ROOT/W4_CLI/W4_NODE 环境变量；强制 --offline；HOME/USERPROFILE 隔离；
// 移除名字匹配 API_KEY/TOKEN/SECRET/CREDENTIAL 的环境变量；增加 waitFor/respond/finish。
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

export function beginSession(opts = {}) {
  const root = process.env.W4_ROOT;
  if (!root) throw new Error("W4_ROOT missing");
  const agent = path.join(root, "agent");
  const home = path.join(root, "home");
  const cwd = opts.cwd || path.join(root, "cwd");
  const nodeExe = process.env.W4_NODE;
  const cli = process.env.W4_CLI;
  const extraArgs = opts.args || [];
  const extraEnv = opts.env || {};
  const env = { ...process.env, PI_CODING_AGENT_DIR: agent, HOME: home, USERPROFILE: home, ...extraEnv };
  for (const k of Object.keys(env)) {
    if (/API_KEY|TOKEN|SECRET|CREDENTIAL/i.test(k)) delete env[k];
    if (["W4_ROOT", "W4_CLI", "W4_NODE", "W4_CWD"].includes(k)) delete env[k];
  }
  const args = ["--mode", "rpc", "--no-session", "--offline", ...extraArgs];
  const proc = spawn(nodeExe, [cli, ...args], { cwd, env, stdio: ["pipe", "pipe", "pipe"] });
  const transcript = [];
  let buf = "";
  let stderr = "";
  const pending = new Map();
  let idSeq = 0;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  proc.stdout.setEncoding("utf8");
  proc.stdout.on("data", (d) => {
    buf += d;
    let idx;
    while ((idx = buf.indexOf("\n")) >= 0) {
      const line = buf.slice(0, idx).replace(/\r$/, "");
      buf = buf.slice(idx + 1);
      if (!line.trim()) continue;
      let obj;
      try { obj = JSON.parse(line); } catch { obj = { _unparsed: line.slice(0, 2000) }; }
      transcript.push({ t: Date.now(), dir: "out", obj });
      if (obj.type === "response" && obj.id && pending.has(obj.id)) {
        const { resolve } = pending.get(obj.id);
        pending.delete(obj.id);
        resolve(obj);
      }
    }
  });
  proc.stderr.setEncoding("utf8");
  proc.stderr.on("data", (d) => { stderr += d; });
  const exited = new Promise((resolve) => proc.once("exit", (code, signal) => resolve({ code, signal })));

  const send = (obj) => {
    transcript.push({ t: Date.now(), dir: "in", obj });
    try { proc.stdin.write(JSON.stringify(obj) + "\n"); } catch (e) { transcript.push({ t: Date.now(), dir: "note", obj: { writeError: String(e) } }); }
  };
  const request = (obj, timeout = 20000) => {
    const id = "w4-req-" + (++idSeq);
    return new Promise((resolve) => {
      const timer = setTimeout(() => { pending.delete(id); resolve({ type: "timeout", id, _queued: obj }); }, timeout);
      pending.set(id, { resolve: (v) => { clearTimeout(timer); resolve(v); } });
      send({ id, ...obj });
    });
  };
  const all = () => transcript.map((e) => e.obj);
  async function waitFor(pred, timeout = 20000) {
    const t0 = Date.now();
    while (Date.now() - t0 < timeout) {
      for (const e of transcript) {
        if (e._seen || e.dir !== "out") continue;
        if (pred(e.obj, e)) { e._seen = true; return e.obj; }
      }
      await sleep(80);
    }
    return null;
  }
  const respond = (id, payload) => send({ type: "extension_ui_response", id, ...payload });
  async function finish(outPath, { killAfterMs = 8000 } = {}) {
    try { proc.stdin.end(); } catch {}
    await sleep(600);
    const ex = await Promise.race([exited, sleep(killAfterMs).then(() => null)]);
    if (!ex) { try { proc.kill("SIGKILL"); } catch {} }
    fs.mkdirSync(path.dirname(outPath), { recursive: true });
    fs.writeFileSync(outPath, JSON.stringify({ stderr, exit: ex, transcript }, null, 1));
    return { stderr, exit: ex, frames: transcript.length, outPath };
  }
  return { proc, transcript, send, request, waitFor, respond, sleep, finish, exited, stderr: () => stderr, root };
}
