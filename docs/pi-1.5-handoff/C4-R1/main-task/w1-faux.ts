
import { createFauxCore, fauxAssistantMessage, fauxToolCall } from "@earendil-works/pi-ai";

export default function (pi: any) {
  const script = JSON.parse(process.env.W1_FAUX_SCRIPT || "[]");
  const faux = createFauxCore({ provider: "w1faux", api: "w1faux", models: [{ id: "w1-model", name: "W1 Faux" }], tokensPerSecond: 100000 });
  const responses = script.map((step: any) => {
    if (step.toolCall) return fauxAssistantMessage([fauxToolCall(step.toolCall.name, step.toolCall.arguments)], { stopReason: "toolUse" });
    return fauxAssistantMessage(step.text ?? "done");
  });
  faux.setResponses(responses);
  pi.registerProvider("w1faux", {
    name: "W1 Faux",
    baseUrl: "http://127.0.0.1:0",
    apiKey: "w1-dummy",
    api: faux.api,
    models: faux.models.map((m: any) => ({
      id: m.id, name: m.name, api: faux.api, reasoning: false, input: ["text"],
      cost: m.cost, contextWindow: m.contextWindow, maxTokens: m.maxTokens,
    })),
    streamSimple: faux.streamSimple,
  });
}
