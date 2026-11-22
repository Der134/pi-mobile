import fs from "node:fs";
import { createFauxCore, fauxAssistantMessage, fauxToolCall } from "@earendil-works/pi-ai";

export default function (pi: any) {
  const faux = createFauxCore({ provider: "w4faux", api: "w4faux", models: [{ id: "w4-model", name: "W4 Faux" }], tokensPerSecond: 100000 });
  const load = (): any[] => {
    if (process.env.PI_SUBAGENT_CHILD || process.env.PI_SUBAGENT_RUNNER_PID) return [{text:"W4-CHILD-OK"}];
    try {
      const raw = fs.readFileSync(process.env.W4_FAUX_SCRIPT_FILE || "", "utf8");
      const v = JSON.parse(raw);
      return Array.isArray(v) ? v : [];
    } catch {
      return [];
    }
  };
  const build = (script: any[]) => script.map((step: any) => {
    if (step && step.toolCall) return fauxAssistantMessage([fauxToolCall(step.toolCall.name, step.toolCall.arguments)], { stopReason: "toolUse" });
    return fauxAssistantMessage((step && step.text) ?? "done");
  });
  faux.setResponses(build(load()));
  pi.on("before_agent_start", async () => { faux.setResponses(build(load())); });
  pi.registerProvider("w4faux", {
    name: "W4 Faux",
    baseUrl: "http://127.0.0.1:0",
    apiKey: "w4-dummy",
    api: faux.api,
    models: faux.models.map((m: any) => ({ id: m.id, name: m.name, api: faux.api, reasoning: false, input: ["text"], cost: m.cost, contextWindow: m.contextWindow, maxTokens: m.maxTokens })),
    streamSimple: faux.streamSimple,
  });
}
