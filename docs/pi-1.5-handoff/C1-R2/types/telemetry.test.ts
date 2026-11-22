export const telemetrySnapshots:unknown[]=[];
import { getHeapStatistics } from "node:v8";
import { InMemoryTelemetryContext, type TelemetrySpan } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R2-4a249bca66324348b2401c7337643747/engine150/pi-apk/node_modules/%40earendil-works/pi-telemetry/dist/index.js";
import { describe, expect, it, vi } from "./telemetry-assert.mjs";
import { lazyStream } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R2-4a249bca66324348b2401c7337643747/engine150/pi-apk/node_modules/%40earendil-works/pi-ai/dist/api/lazy.js";
import { AI_TELEMETRY_SCHEMA, createModels, createProvider } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R2-4a249bca66324348b2401c7337643747/engine150/pi-apk/node_modules/%40earendil-works/pi-ai/dist/models.js";
import { observeModelRequest } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R2-4a249bca66324348b2401c7337643747/engine150/pi-apk/node_modules/%40earendil-works/pi-ai/dist/telemetry.js";
import type { AssistantMessage, AssistantMessageEvent, DeferredHandle, Model } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R2-4a249bca66324348b2401c7337643747/engine150/pi-apk/node_modules/%40earendil-works/pi-ai/dist/types.js";
import { AssistantMessageEventStream } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R2-4a249bca66324348b2401c7337643747/engine150/pi-apk/node_modules/%40earendil-works/pi-ai/dist/utils/event-stream.js";


const model: Model<"telemetry-test"> = {
	id: "model",
	name: "Model",
	api: "telemetry-test",
	provider: "test",
	baseUrl: "https://example.test",
	reasoning: true,
	input: ["text"],
	cost: { input: 1, output: 2, cacheRead: 3, cacheWrite: 4 },
	contextWindow: 1000,
	maxTokens: 100,
};
const handle: DeferredHandle = { provider: model.provider, modelId: model.id, api: model.api, id: "deferred-secret" };

function message(stopReason: AssistantMessage["stopReason"] = "stop"): AssistantMessage {
	return {
		role: "assistant",
		api: model.api,
		provider: model.provider,
		model: model.id,
		content: [
			{ type: "text", text: "text-secret" },
			{ type: "thinking", thinking: "thinking-secret" },
			{ type: "toolCall", id: "call-secret", name: "lookup", arguments: { value: "argument-secret" } },
		],
		usage: {
			input: 11,
			output: 22,
			cacheRead: 33,
			cacheWrite: 44,
			totalTokens: 110,
			cost: { input: 0.1, output: 0.2, cacheRead: 0.3, cacheWrite: 0.4, total: 1 },
		},
		responseId: "response",
		stopReason,
		timestamp: Date.now(),
	};
}

function events(result: AssistantMessage): AssistantMessageEvent[] {
	const toolCall = result.content[2];
	if (toolCall.type !== "toolCall") throw new Error("Missing tool call");
	return [
		{ type: "start", partial: result },
		{ type: "text_delta", contentIndex: 0, delta: "text-secret", partial: result },
		{ type: "text_end", contentIndex: 0, content: "text-secret", partial: result },
		{ type: "thinking_end", contentIndex: 1, content: "thinking-secret", partial: result },
		{ type: "toolcall_delta", contentIndex: 2, delta: '{"value":', partial: result },
		{ type: "toolcall_delta", contentIndex: 2, delta: '"argument-secret"}', partial: result },
		{ type: "toolcall_end", contentIndex: 2, toolCall, partial: result },
		result.stopReason === "error" || result.stopReason === "aborted"
			? { type: "error", reason: result.stopReason, error: result }
			: {
					type: "done",
					reason: result.stopReason === "pending" ? "deferred" : result.stopReason,
					message: result,
				},
	];
}

function setup(result: AssistantMessage = message()) {
	const models = createModels();
	const streamEvents = events(result);
	const respond = () => {
		const stream = new AssistantMessageEventStream();
		for (const event of streamEvents) stream.push(event);
		stream.end(result);
		return stream;
	};
	models.setProvider(
		createProvider({
			id: model.provider,
			models: [model],
			auth: { apiKey: { name: "Test", resolve: async () => ({ auth: {} }) } },
			api: { stream: respond, streamSimple: respond, fetchDeferred: respond },
		}),
	);
	return { models, streamEvents };
}

async function settled(telemetry: InMemoryTelemetryContext): Promise<void> {
	await vi.waitFor(() => expect(telemetry.getSpans().every((span) => span.settled)).toBe(true));telemetrySnapshots.push({spans:telemetry.getSpans(),metrics:telemetry.getMetrics()});
}

describe("AI telemetry", () => {
	it.each(["stream", "streamSimple", "streamDeferred"] as const)(
		"observes %s without changing delivered events or results",
		async (method) => {
			const telemetry = new InMemoryTelemetryContext();
			const result = message();
			const { models, streamEvents } = setup(result);
			await telemetry.startSpan({ name: "caller" }, async (parent) => {
				const stream =
					method === "streamDeferred"
						? models.streamDeferred(model, handle, { telemetry: parent })
						: models[method](model, { messages: [] }, { telemetry: parent, reasoning: "high" });
				const received: AssistantMessageEvent[] = [];
				for await (const event of stream) received.push(event);
				expect(received).toEqual(streamEvents);
				for (const [index, event] of received.entries()) expect(event).toBe(streamEvents[index]);
				expect(await stream.result()).toBe(result);
			});
			await settled(telemetry);
			const [parent, span] = telemetry.getSpans();
			expect(span.name).toBe(method === "streamDeferred" ? "pi.ai.poll" : "pi.ai.request");
			expect(span.parentId).toBe(parent.id);
			expect(span.attributes).toEqual({
				provider: "test",
				api: "telemetry-test",
				model: "model",
				...(method === "streamDeferred" ? {} : { reasoning: "high" }),
				stop: "stop",
				"usage.input": 11,
				"usage.output": 22,
				"usage.cache_read": 33,
				"usage.cache_write": 44,
				"cost.total": 1,
				"response.id": "response",
			});
			expect(span.events).toEqual([
				{ name: "pi.ai.first_chunk", attributes: {} },
				{ name: "pi.ai.block", attributes: { type: "text", index: 0, chars: 11 } },
				{ name: "pi.ai.block", attributes: { type: "thinking", index: 1, chars: 15 } },
				{ name: "pi.ai.block", attributes: { type: "tool_call", index: 2, chars: 27, tool: "lookup" } },
			]);
			expect(JSON.stringify(span)).not.toMatch(
				/text-secret|thinking-secret|argument-secret|call-secret|deferred-secret/,
			);
			const measurements = telemetry.getMetrics();
			expect(measurements).toHaveLength(7);
			expect(measurements.filter((measurement) => measurement.kind === "counter").map(({ value }) => value)).toEqual(
				[11, 22, 33, 44, 1],
			);
			for (const measurement of measurements) {
				expect(Object.keys(measurement.attributes).sort()).toEqual(
					measurement.name === "pi.ai.tokens"
						? ["kind", "model", "provider"]
						: measurement.name === "pi.ai.request.duration"
							? ["model", "provider", "stop"]
							: ["model", "provider"],
				);
				if (measurement.kind === "histogram") expect(measurement.context).toEqual(span.context);
			}
		},
	);

	it.each(["error", "aborted"] as const)("reports %s status without error attributes or events", async (reason) => {
		const telemetry = new InMemoryTelemetryContext();
		const result = { ...message(reason), errorMessage: "error-secret" };
		const { models } = setup(result);
		expect(
			await telemetry.startSpan({ name: "caller" }, (span) =>
				models.completeSimple(model, { messages: [] }, { telemetry: span }),
			),
		).toBe(result);
		await settled(telemetry);
		const [, span] = telemetry.getSpans();
		expect(span.status).toEqual(
			reason === "error"
				? { status: "error", error: { name: "provider_error", message: "error-secret" } }
				: { status: "ok" },
		);
		expect(span.attributes.stop).toBe(reason);
		expect(JSON.stringify(span.attributes)).not.toContain("error-secret");
		expect(JSON.stringify(span.events)).not.toContain("error-secret");
		if (reason === "aborted") expect(JSON.stringify(span)).not.toContain("error-secret");
	});

	it.each([false, true])("bounds poll error messages, including missing messages (missing=%s)", async (missing) => {
		const telemetry = new InMemoryTelemetryContext();
		const result = message("error");
		if (!missing) result.errorMessage = `${"x".repeat(500)}discarded-tail`;
		const { models } = setup(result);
		expect(
			await telemetry.startSpan({ name: "caller" }, (span) =>
				models.fetchDeferred(model, handle, { telemetry: span }),
			),
		).toBe(result);
		await settled(telemetry);
		const [, span] = telemetry.getSpans();
		expect(span.status).toEqual({
			status: "error",
			error: { name: "provider_error", message: missing ? "" : "x".repeat(500) },
		});
		expect(JSON.stringify(span)).not.toContain("discarded-tail");
		expect(JSON.stringify(span.attributes)).not.toContain("xxx");
		expect(JSON.stringify(span.events)).not.toContain("xxx");
	});

});
