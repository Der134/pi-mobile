import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const probeOut = path.join(root, "logs", "p0-probe.json");
const s = beginSession({
  args: ["-e", path.join(root, "repro", "w4-probe-ui.ts")],
  env: { W4_PROBE_OUT: probeOut },
});
await s.sleep(2500);
const state = await s.request({ type: "get_state" }, 30000);
const cmds = await s.request({ type: "get_commands" }, 30000);
await s.sleep(1000);
const probe = JSON.parse(fs.readFileSync(probeOut, "utf8"));
const cmdList = (cmds?.data?.commands ?? []).map((c) => ({ name: c.name, source: c.source ?? null }));
const ext = cmdList.filter((c) => c.source === "extension");
const toolNames = probe.tools.map((t) => t.name);
const out = {
  engine: { piVersion: probe.piCodingVersion, piAiVersion: probe.piAiVersion, mode: probe.mode, hasUI: probe.hasUI, execPath: probe.execPath, cwd: probe.cwd },
  state: { sessionId: state?.data?.sessionId, model: state?.data?.model?.id, messageCount: state?.data?.messageCount },
  toolCount: toolNames.length,
  toolNames,
  commandCount: cmdList.length,
  extensionCommandCount: ext.length,
  extensionCommands: ext.map((c) => c.name),
};
fs.writeFileSync(path.join(root, "logs", "p0-registry.json"), JSON.stringify(out, null, 1));
const r = await s.finish(path.join(root, "logs", "p0-load-raw.json"));
console.log(JSON.stringify({ toolCount: out.toolCount, toolNames: out.toolNames, cmdCount: out.commandCount, extCmdCount: out.extensionCommandCount, exit: r.exit, stderrHead: r.stderr.slice(0, 600) }));
