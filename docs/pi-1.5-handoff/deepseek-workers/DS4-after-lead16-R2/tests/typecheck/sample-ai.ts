// Strict type example: a tool definition may carry local schema documents that never reach a provider request.
import { validateToolArguments } from "../src-official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/src/utils/validation.ts";
import type { Tool, ToolCall } from "../src-official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/src/types.ts";

const documents = {
	"https://example.test/schemas/kind": { type: "string" },
	"https://example.test/schemas/meta": { $id: "https://example.test/schemas/meta", type: "object" },
};

const tool: Tool = {
	name: "typed_tool",
	description: "type example",
	parameters: { type: "object", properties: { value: { $ref: "https://example.test/schemas/kind" } } },
	schemaDocuments: documents,
};

const call: ToolCall = { type: "toolCall", id: "call-1", name: "typed_tool", arguments: { value: "ok" } };
export const validated: unknown = validateToolArguments(tool, call);

const withoutDocuments: Tool = { name: "plain", description: "plain", parameters: { type: "object" } };
export const validatedPlain: unknown = validateToolArguments(withoutDocuments, { type: "toolCall", id: "call-2", name: "plain", arguments: {} });

// @ts-expect-error schemaDocuments values must be JSON schemas (boolean | object), not numbers.
const badDocument: Tool = { name: "bad", description: "bad", parameters: { type: "object" }, schemaDocuments: { "https://example.test/bad": 42 } };
export const bad: Tool = badDocument;
