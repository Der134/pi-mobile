
import fs from "node:fs";
import path from "node:path";
import { runSession, finish } from "./rpc-lib.mjs";
const script = [
  { toolCall: { name: "ask_user_question", arguments: { questions: [
      { header: "Probe", question: "Which option should the probe choose?",
        options: [ { label: "Alpha", description: "first option" }, { label: "Beta", description: "second option" } ] }
  ] } } },
  { text: "Answer recorded." },
];
const s = runSession({ tag: "t4", steps: [], args: ["-e", path.join(process.env.W1_ROOT, "w1-faux.ts")],
  env: { W1_FAUX_SCRIPT: JSON.stringify(script) } });
await s.sleep(1500);
const log = [];
async function waitFor(pred, ms = 20000) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    for (const e of s.transcript) if (!e._seen && e.dir === "out" && pred(e.obj)) { e._seen = true; return e.obj; }
    await s.sleep(150);
  }
  return null;
}
// model
const models = await s.request({ type: "get_available_models" }, 15000); log.push(["get_available_models", models]);
const set = await s.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 15000); log.push(["set_model", set]);
const prompt = await s.request({ type: "prompt", message: "Ask me which option to use." }, 20000); log.push(["prompt", prompt]);
const dialog = await waitFor(o => o.type === "extension_ui_request" && (o.method === "select" || o.method === "confirm" || o.method === "input"));
log.push(["dialog", dialog]);
if (dialog) {
  const answer = dialog.method === "select" ? (dialog.options?.[0] ?? "alpha") : (dialog.method === "confirm" ? true : "typed answer");
  s.transcript.push({ t: Date.now(), dir: "note", obj: { replyTo: dialog.id, method: dialog.method, answer } });
  s.send({ type: "extension_ui_response", id: dialog.id, ...(dialog.method === "confirm" ? { confirmed: true } : { value: answer }) });
}
// wait for settle event or final message
const settle = await waitFor(o => o.type === "agent_settled", 30000);
log.push(["agent_settled", settle]);
const msgs = await s.request({ type: "get_messages" }, 15000); log.push(["get_messages", msgs]);
await finish(s, path.join(process.env.W1_ROOT, "logs", "t4-ask.json"));
fs.writeFileSync(path.join(process.env.W1_ROOT, "logs", "t4-summary.json"), JSON.stringify(log.map(([k,v])=>[k, v && typeof v === "object" ? JSON.parse(JSON.stringify(v).slice(0,4000)) : v]), null, 1));
console.log(JSON.stringify({ dialog: dialog ? { method: dialog.method, options: dialog.options } : null, prompt: prompt?.data, settle: settle?.type }));
