import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';import {McpClient,StdioTransport} from '@earendil-works/pi-mcp';import {Agent} from '@earendil-works/pi-agent-core';import {createFauxCore,fauxAssistantMessage,fauxToolCall} from '@earendil-works/pi-ai';
const root=process.env.C1_ROOT!;const out=path.join(root,'delivery/sdk-r3');assert(!fs.existsSync(out));fs.mkdirSync(out);const client=new McpClient({name:'C1-R3 independent SDK',version:'1'});await client.connect(new StdioTransport({command:process.execPath,args:[path.join(root,'mcp-r3.mjs')],env:{...process.env,C1_MARKER:path.join(out,'mcp.jsonl')}}));
import type { AgentTool } from "@earendil-works/pi-agent-core";
import { toLlmContent } from "@earendil-works/pi-mcp";

const tools: AgentTool[] = (await client.listTools()).map((tool) => ({
	// Providers allow at most 64 characters of [A-Za-z0-9_-].
	name: `mcp_${tool.name}`.replace(/[^A-Za-z0-9_-]/g, "_").slice(0, 64),
	label: tool.title ?? tool.name,
	description: tool.description ?? tool.name,
	// Providers require an object schema, and some reject one without `properties`.
	parameters: { ...tool.inputSchema, type: "object", properties: tool.inputSchema.properties ?? {} },
	execute: async (_toolCallId, params, signal) => {
		const result = await client.callTool(tool.name, params as Record<string, unknown>, { signal });
		// MCP reports tool failures in the result instead of as a protocol error.
		return { content: toLlmContent(result), details: undefined, isError: result.isError === true };
	},
}));

const agentTools=tools;

import {
	type CodemodeJsonSchema,
	CodemodeSandbox,
	type CodemodeTool,
	renderDeclarations,
} from "@earendil-works/pi-codemode";
import { obj, str } from "@earendil-works/pi-schema";

const sandboxTools: CodemodeTool[] = agentTools.map((tool) => ({
	name: tool.name,
	description: tool.description,
	inputSchema: tool.parameters as CodemodeJsonSchema,
	outputSchema: (tool.outputSchema as CodemodeJsonSchema | undefined) ?? { type: "string" },
	execute: async (args, { signal }) => {
		const result = await tool.execute("nested", args as never, signal);
		if (tool.outputSchema && result.structuredContent !== undefined) return result.structuredContent;
		return result.content.map((block) => (block.type === "text" ? block.text : "")).join("\n");
	},
}));

const codemodeParameters = obj({ code: str() });
const codemodeTool: AgentTool<typeof codemodeParameters> = {
	name: "codemode",
	label: "Codemode",
	description: `Run JavaScript that calls tools as \`await tools.<name>(args)\`. Output with text() or return.\n\n${renderDeclarations({ tools: sandboxTools })}`,
	parameters: codemodeParameters,
	execute: async (_toolCallId, { code }, signal) => {
		const sandbox = new CodemodeSandbox({ tools: sandboxTools });
		try {
			const result = await sandbox.execute(code, { signal });
			const content = [...result.output];
			if (result.ok && result.value !== undefined) content.push({ type: "text", text: JSON.stringify(result.value) });
			if (!result.ok) content.push({ type: "text", text: result.error.stack ?? result.error.message });
			return { content, details: undefined, isError: !result.ok };
		} finally {
			await sandbox.close();
		}
	},
};

const faux=createFauxCore({tokenSize:{min:32,max:32}});faux.setResponses([fauxAssistantMessage([fauxToolCall(agentTools[0].name,{path:'sdk',limit:'9',tags:'one'})],{stopReason:'toolUse'}),fauxAssistantMessage('done')]);const agent=new Agent({initialState:{model:faux.getModel(),tools:agentTools},streamFn:faux.streamSimple});const events:unknown[]=[];agent.subscribe(e=>{events.push(structuredClone(e));});await agent.prompt('MCP README plain JSON tool');await agent.waitForIdle();fs.writeFileSync(path.join(out,'mcp-result.json'),JSON.stringify({calls:faux.state.callCount,messages:agent.state.messages,events},null,2));assert.equal(faux.state.callCount,2);assert(agent.state.messages.some(m=>m.role==='toolResult'&&m.content.some(c=>c.type==='text'&&JSON.parse(c.text).limit===9)));
agent.state.tools=[codemodeTool];faux.setResponses([fauxAssistantMessage([fauxToolCall('codemode',{code:'text(await tools.'+agentTools[0].name+'({path:"codemode",limit:7,tags:["x"]}));'})],{stopReason:'toolUse'}),fauxAssistantMessage('done')]);await agent.prompt('Codemode README tool');await agent.waitForIdle();fs.writeFileSync(path.join(out,'codemode-result.json'),JSON.stringify({calls:faux.state.callCount,messages:agent.state.messages,events},null,2));assert.equal(faux.state.callCount,4);const result=agent.state.messages.findLast(m=>m.role==='toolResult');assert(result&&result.role==='toolResult'&&!result.isError);await client.close();fs.writeFileSync(path.join(out,'summary.json'),JSON.stringify({fauxCalls:faux.state.callCount,mcpCalls:fs.readFileSync(path.join(out,'mcp.jsonl'),'utf8').trim().split('\n').map(x=>JSON.parse(x)).filter(x=>x.method==='tools/call').length},null,2));
