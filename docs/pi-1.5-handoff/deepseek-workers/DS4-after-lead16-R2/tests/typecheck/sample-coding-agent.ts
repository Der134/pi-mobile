// Strict type example: the extension ToolDefinition and both projections accept schemaDocuments.
import { Type } from "typebox";
import type { ToolDefinition } from "../src-official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/extensions/types.ts";
import {
	createToolDefinitionFromAgentTool,
	wrapToolDefinition,
	wrapToolDefinitions,
} from "../src-official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/coding-agent/src/core/tools/tool-definition-wrapper.ts";

const documents = {
	"https://example.test/schemas/kind": { type: "string" },
};

const definition: ToolDefinition = {
	name: "typed_extension_tool",
	label: "typed extension tool",
	description: "type example",
	parameters: Type.Object({ value: Type.String() }),
	schemaDocuments: documents,
	execute: async () => ({ content: [], details: undefined }),
};

const agentTool = wrapToolDefinition(definition);
export const documentsOnAgentTool: unknown = agentTool.schemaDocuments;

const many = wrapToolDefinitions([definition]);
export const documentsOnMany: unknown = many[0]?.schemaDocuments;

const rebuilt = createToolDefinitionFromAgentTool(agentTool);
export const documentsOnRebuilt: unknown = rebuilt.schemaDocuments;

const plain: ToolDefinition = {
	name: "plain_extension_tool",
	label: "plain",
	description: "plain",
	parameters: Type.Object({}),
	execute: async () => ({ content: [], details: undefined }),
};
export const plainHasDocuments: boolean = wrapToolDefinition(plain).schemaDocuments !== undefined;

// @ts-expect-error schemaDocuments values must be JSON schemas (boolean | object), not numbers.
const badDefinition: ToolDefinition = { ...plain, schemaDocuments: { "https://example.test/bad": 42 } };
export const bad: ToolDefinition = badDefinition;
