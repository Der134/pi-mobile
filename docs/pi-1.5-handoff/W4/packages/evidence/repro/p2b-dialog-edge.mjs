import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;
const turns = [];
const rec = (k, v) => turns.push({ k, v });

// Session 1: timeout / late reply / concurrent / fire-and-forget frames / restart with pending dialog
const s1 = beginSession({ args: ["-e", path.join(root, "repro", "w4-probe-ui.ts")], env: { W4_PROBE_OUT: path.join(root, "logs", "p2b-probe.json") } });
await s1.sleep(2000);
// timeout select
await s1.request({ type: "prompt", message: "/w4-ui timeout" }, 15000);
const tf = await s1.waitFor((o) => o.type === "extension_ui_request" && o.method === "select" && String(o.title ?? "").includes("W4 timeout title"), 15000);
rec("timeoutFrame", { id: tf?.id ?? null, method: tf?.method, hasTimeout: Object.prototype.hasOwnProperty.call(tf ?? {}, "timeout"), timeoutValue: tf?.timeout ?? null, options: tf?.options ?? null });
await s1.sleep(4200); // 超过引擎侧 2500ms 超时
const timeoutNotify = await s1.waitFor((o) => o.type === "extension_ui_request" && o.method === "notify" && String(o.message ?? "").includes("W4 timeout result="), 10000);
rec("timeoutNotify", timeoutNotify?.message ?? null);
if (tf) s1.respond(tf.id, { value: "T1" }); // 迟到回执
await s1.sleep(1200);
rec("lateReplyAccepted", s1.transcript.some((e) => (e.obj?.type === "extension_ui_response") )) ;
// concurrent dialogs
await s1.request({ type: "prompt", message: "/w4-ui concurrent" }, 15000);
const cf1 = await s1.waitFor((o) => o.type === "extension_ui_request" && o.method === "select" && String(o.title ?? "").includes("W4 concurrent A"), 15000);
const cf2 = await s1.waitFor((o) => o.type === "extension_ui_request" && o.method === "confirm" && String(o.title ?? "").includes("W4 concurrent B"), 15000);
rec("concurrentFrames", { select: cf1?.id ?? null, confirm: cf2?.id ?? null, selectTitle: cf1?.title ?? null, confirmMessage: cf2?.message ?? null });
if (cf2) s1.respond(cf2.id, { confirmed: true }); // 先回第二个
await s1.sleep(300);
if (cf1) s1.respond(cf1.id, { value: "A2" });
await s1.sleep(2500);
const concurrentNotify = await s1.waitFor((o) => o.type === "extension_ui_request" && o.method === "notify" && String(o.message ?? "").includes("W4 concurrent results="), 10000);
rec("concurrentNotify", concurrentNotify?.message ?? null);
// fire-and-forget frames: two widget keys same placement, ANSI, status, title, editor text
await s1.request({ type: "prompt", message: "/w4-ui ff" }, 15000);
await s1.sleep(2500);
const ff = s1.transcript.filter((e) => e.dir === "out" && e.obj?.type === "extension_ui_request" && ["setStatus", "setWidget", "setTitle", "set_editor_text", "notify"].includes(e.obj.method)).map((e) => e.obj);
rec("ffFrames", ff);
// pending dialog then abrupt engine kill (restart scenario)
await s1.request({ type: "prompt", message: "/w4-ui select" }, 15000);
const pendingFrame = await s1.waitFor((o) => o.type === "extension_ui_request" && o.method === "select" && String(o.title ?? "").includes("W4 select title"), 15000);
rec("pendingBeforeRestart", pendingFrame?.id ?? null);
try { s1.proc.kill("SIGKILL"); } catch {}
await s1.exited.catch(() => {});

// Session 2: fresh engine; late response to old dialog id must be ignored; no stale dialog frames
const s2 = beginSession({ args: ["-e", path.join(root, "repro", "w4-probe-ui.ts")], env: { W4_PROBE_OUT: path.join(root, "logs", "p2b-probe2.json") } });
await s2.sleep(1800);
if (pendingFrame) s2.respond(pendingFrame.id, { value: "A1" });
await s2.sleep(1200);
const st2 = await s2.request({ type: "get_state" }, 15000);
const staleDialogs = s2.transcript.filter((e) => e.dir === "out" && e.obj?.type === "extension_ui_request" && ["select", "confirm", "input", "editor"].includes(e.obj.method));
rec("restart", { getStateOk: st2?.type === "response" && st2?.success !== false, staleDialogFrames: staleDialogs.length, sessionId: st2?.data?.sessionId ?? null });
await s2.finish(path.join(root, "logs", "p2b-restart-raw.json"));
// s1 finish raw with its own transcript (killed); write manually
fs.writeFileSync(path.join(root, "logs", "p2b-session1-raw.json"), JSON.stringify({ stderr: s1.stderr(), exit: null, transcript: s1.transcript, killed: true }, null, 1));
fs.writeFileSync(path.join(root, "logs", "p2b-dialog-edge-summary.json"), JSON.stringify(turns, null, 1));
console.log(JSON.stringify({ turns: turns.map(t=>({k:t.k, v: typeof t.v === "string" ? t.v.slice(0,200) : t.v?.length !== undefined ? ("len=" + t.v.length) : t.v})) }));
