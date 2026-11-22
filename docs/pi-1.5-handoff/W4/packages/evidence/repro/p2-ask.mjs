import fs from "node:fs";
import path from "node:path";
import { beginSession } from "./w4-rpc.mjs";
const root = process.env.W4_ROOT;

function extractToolResults(raw) {
  return raw.transcript.filter((e) => e.obj?.type === "tool_execution_end").map((e) => ({
    toolName: e.obj.toolName,
    isError: e.obj.isError,
    content: (e.obj.result?.content ?? []).map((c) => c.text ?? "[" + c.type + "]").join("\n").slice(0, 1600),
    details: e.obj.result?.details ?? null,
  }));
}

// ---- Case A: 3 questions in one ask_user_question call ----
const scriptA = [
  { toolCall: { name: "ask_user_question", arguments: { questions: [
    { header: "Pick", question: "Which option should W4 pick?", options: [
      { label: "Alpha", description: "first option" }, { label: "Beta", description: "second option" } ] },
    { header: "Multi", question: "Which features apply?", multiSelect: true, options: [
      { label: "One", description: "one" }, { label: "Two", description: "two" }, { label: "Three", description: "three" } ] },
    { header: "Free", question: "Name it, custom is allowed", options: [
      { label: "Gamma", description: "gamma" }, { label: "Delta", description: "delta" } ] },
  ] } } },
  { text: "A done." },
];
const a = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { W1_FAUX_SCRIPT: JSON.stringify(scriptA) } });
await a.sleep(1500);
const aModels = await a.request({ type: "get_available_models" }, 20000);
const aSet = await a.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const aPrompt = await a.request({ type: "prompt", message: "Ask the three questions." }, 20000);
const q1 = await a.waitFor((o) => o.type === "extension_ui_request" && o.method === "select" && String(o.title ?? "").includes("Which option should W4 pick"), 20000);
const q1Reply = q1 ? "2. Beta — second option" : null;
if (q1) a.respond(q1.id, { value: q1Reply });
const q2 = await a.waitFor((o) => o.type === "extension_ui_request" && o.method === "input" && String(o.title ?? "").includes("Which features apply"), 20000);
const q2Reply = "1,3; plus custom text";
if (q2) a.respond(q2.id, { value: q2Reply });
const q3 = await a.waitFor((o) => o.type === "extension_ui_request" && o.method === "select" && String(o.title ?? "").includes("Name it, custom is allowed"), 20000);
const q3Reply = "typed custom answer delta";
if (q3) a.respond(q3.id, { value: q3Reply });
await a.sleep(3000);
const aSettle = await a.waitFor((o) => o.type === "agent_settled", 20000);
await a.finish(path.join(root, "logs", "p2a-ask-tool-raw.json"));
const rawA = JSON.parse(fs.readFileSync(path.join(root, "logs", "p2a-ask-tool-raw.json"), "utf8"));

// ---- Case B: cancellation of questionnaire ----
const scriptB = [
  { toolCall: { name: "ask_user_question", arguments: { questions: [
    { header: "Cancel", question: "This one will be cancelled", options: [
      { label: "Yes", description: "yes" }, { label: "No", description: "no" } ] } ] } } },
  { text: "B done." },
];
const b = beginSession({ args: ["-e", path.join(root, "repro", "w1-faux.ts")], env: { W1_FAUX_SCRIPT: JSON.stringify(scriptB) } });
await b.sleep(1500);
await b.request({ type: "get_available_models" }, 20000);
await b.request({ type: "set_model", provider: "w1faux", modelId: "w1-model" }, 20000);
const bPrompt = await b.request({ type: "prompt", message: "Ask and I will cancel." }, 20000);
const bq = await b.waitFor((o) => o.type === "extension_ui_request" && o.method === "select" && String(o.title ?? "").includes("This one will be cancelled"), 20000);
if (bq) b.respond(bq.id, { cancelled: true });
await b.sleep(2500);
const bSettle = await b.waitFor((o) => o.type === "agent_settled", 20000);
await b.finish(path.join(root, "logs", "p2b-ask-cancel-raw.json"));
const rawB = JSON.parse(fs.readFileSync(path.join(root, "logs", "p2b-ask-cancel-raw.json"), "utf8"));

const out = {
  caseA: {
    questions: [
      { frameMethod: q1?.method, frameHasTimeout: Object.prototype.hasOwnProperty.call(q1 ?? {}, "timeout"), options: q1?.options, reply: q1Reply },
      { frameMethod: q2?.method, titleHasInstructions: String(q2?.title ?? "").includes("comma-separated"), placeholder: q2?.placeholder, reply: q2Reply },
      { frameMethod: q3?.method, options: q3?.options, reply: q3Reply },
    ],
    promptDisposition: aPrompt?.data ?? aPrompt?.type,
    settle: aSettle?.type ?? null,
    toolResults: extractToolResults(rawA),
  },
  caseB: {
    frameTitle: bq?.title ?? null,
    cancelled: true,
    settle: bSettle?.type ?? null,
    toolResults: extractToolResults(rawB),
  },
};
fs.writeFileSync(path.join(root, "logs", "p2-ask-summary.json"), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ caseA: out.caseA.toolResults.map(r=>({t:r.toolName,e:r.isError,len:r.content.length})), caseB: out.caseB.toolResults.map(r=>({t:r.toolName,e:r.isError,len:r.content.length})) }));
