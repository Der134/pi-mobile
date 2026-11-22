globalThis.__captures=[];
import { Type } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/typebox/build/index.mjs";
import { describe, expect, test } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/shim.mjs";
import { getModel, streamSimple } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/compat.js";
import { resolveTranscriptTools } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/utils/transcript.js";
class PayloadCaptured extends Error {
}
function tool(name) {
    return {
        name,
        description: `${name} tool`,
        parameters: Type.Object({})
    };
}
async function capturePayload(model, context) {
    let captured;
    const stream = streamSimple(model, context, {
        apiKey: "test-key",
        onPayload: (payload)=>{
            captured = payload;
            globalThis.__captures.push({
                model,
                context,
                payload
            });
            throw new PayloadCaptured();
        }
    });
    await stream.result();
    if (!captured) throw new Error("Expected payload capture");
    return captured;
}
const modelBase = {
    baseUrl: "http://127.0.0.1:9",
    reasoning: true,
    input: [
        "text"
    ],
    cost: {
        input: 0,
        output: 0,
        cacheRead: 0,
        cacheWrite: 0
    },
    contextWindow: 100000,
    maxTokens: 1000
};
const baseTool = tool("base_tool");
const lateTool = tool("late_tool");
const dropTool = tool("drop_tool");
async function captureToolHistory(model) {
    const steps = [
        [
            {
                role: "user",
                content: "first",
                timestamp: 1
            }
        ],
        [
            {
                role: "system",
                content: "",
                toolsRemoved: [
                    {
                        name: "drop_tool"
                    }
                ],
                timestamp: 2
            },
            {
                role: "user",
                content: "after removal",
                timestamp: 3
            }
        ],
        [
            {
                role: "system",
                content: "",
                toolsAdded: [
                    lateTool
                ],
                timestamp: 4
            },
            {
                role: "user",
                content: "after first load",
                timestamp: 5
            }
        ],
        [
            {
                role: "system",
                content: "",
                toolsAdded: [
                    tool("later_tool")
                ],
                timestamp: 6
            },
            {
                role: "user",
                content: "after second load",
                timestamp: 7
            }
        ]
    ];
    const messages = [
        {
            role: "system",
            content: "base prompt",
            toolsAdded: [
                baseTool,
                dropTool
            ],
            timestamp: 0
        }
    ];
    const payloads = [];
    for (const step of steps){
        messages.push(...step);
        payloads.push(await capturePayload(model, {
            messages: [
                ...messages
            ]
        }));
    }
    return payloads;
}
function expectGrowingPrefix(inputs) {
    for(let index = 1; index < inputs.length; index++){
        const previous = inputs[index - 1] ?? [];
        expect(inputs[index]?.slice(0, previous.length)).toEqual(previous);
    }
}
const additionalToolsModel = {
    ...modelBase,
    id: "gpt-5.4",
    name: "GPT-5.4",
    api: "openai-responses",
    provider: "openai",
    compat: {
        supportsMidConvoSystemMessages: true,
        supportsAdditionalTools: true
    }
};
const context = {
    messages: [
        {
            role: "system",
            content: "base prompt",
            sections: {
                rules: "<rules>\nold rules\n</rules>",
                docs: "<docs>\nread docs\n</docs>"
            },
            toolsAdded: [
                baseTool
            ],
            timestamp: 0
        },
        {
            role: "user",
            content: "before",
            timestamp: 1
        },
        {
            role: "system",
            content: "updated guidance",
            sections: {
                rules: "<rules>\nnew rules\n</rules>",
                docs: null
            },
            toolsRemoved: [
                {
                    name: "base_tool"
                }
            ],
            toolsAdded: [
                lateTool
            ],
            timestamp: 2
        }
    ]
};
const additionContext = {
    messages: [
        {
            role: "system",
            content: "base prompt",
            toolsAdded: [
                baseTool
            ],
            timestamp: 0
        },
        {
            role: "user",
            content: "before",
            timestamp: 1
        },
        {
            role: "system",
            content: "updated guidance",
            toolsAdded: [
                lateTool
            ],
            timestamp: 2
        }
    ]
};
const anthropicNativeModel = {
    ...modelBase,
    id: "claude-opus-5",
    name: "Claude Opus 5",
    api: "anthropic-messages",
    provider: "anthropic",
    compat: {
        supportsMidConvoSystemMessages: true,
        supportsMidConvoToolChanges: true
    }
};
describe("transcript system messages", ()=>{
    test("sends Anthropic updates and tool changes in native system messages", async ()=>{
        const payload = await capturePayload(anthropicNativeModel, context);
        expect(payload.betas).toContain("inline-tools-2026-09-15");
        expect(payload.betas).not.toContain("mid-conversation-tool-changes-2026-07-01");
        expect(payload.system?.map((block)=>block.text)).toEqual([
            "base prompt\n\n<rules>\nold rules\n</rules>\n\n<docs>\nread docs\n</docs>"
        ]);
        expect(payload.tools).toMatchObject([
            {
                name: "base_tool",
                cache_control: {
                    type: "ephemeral"
                }
            },
            {
                name: "__pi_deferred_placeholder__",
                defer_loading: true
            }
        ]);
        expect(payload.tools).toHaveLength(2);
        expect(payload.tools?.[0]?.defer_loading).toBeUndefined();
        expect(payload.tools?.[1]?.cache_control).toBeUndefined();
        const update = payload.messages.at(-1);
        expect(update).toMatchObject({
            role: "system",
            content: [
                {
                    type: "text"
                },
                {
                    type: "tool_removal",
                    tool: {
                        type: "tool_reference",
                        name: "base_tool"
                    }
                },
                {
                    type: "tool_addition",
                    tool: {
                        type: "tool_definition",
                        definition: {
                            name: "late_tool",
                            description: "late_tool tool"
                        }
                    },
                    cache_control: {
                        type: "ephemeral"
                    }
                }
            ]
        });
        const definition = update?.content[2]?.tool?.definition;
        expect(definition?.cache_control).toBeUndefined();
        expect(definition?.defer_loading).toBeUndefined();
        expect(update?.content[0]?.text).toContain("updated guidance");
        expect(update?.content[0]?.text).toContain("<rules>\nnew rules\n</rules>");
        expect(update?.content[0]?.text).toContain('Removed system prompt section "docs"');
        const initial = await capturePayload(anthropicNativeModel, {
            messages: context.messages.slice(0, 2)
        });
        expect(initial.tools?.map((tool)=>tool.name)).toEqual([
            "base_tool",
            "__pi_deferred_placeholder__"
        ]);
    });
    test("redefines an Anthropic tool by value under the same name", async ()=>{
        const redefinedTool = {
            ...baseTool,
            description: "changed"
        };
        const payload = await capturePayload(anthropicNativeModel, {
            messages: [
                {
                    role: "system",
                    content: "base prompt",
                    toolsAdded: [
                        baseTool
                    ],
                    timestamp: 0
                },
                {
                    role: "user",
                    content: "before",
                    timestamp: 1
                },
                {
                    role: "system",
                    content: "",
                    toolsRemoved: [
                        {
                            name: "base_tool"
                        }
                    ],
                    toolsAdded: [
                        redefinedTool
                    ],
                    timestamp: 2
                }
            ]
        });
        expect(payload.betas).toContain("inline-tools-2026-09-15");
        expect(payload.tools).toMatchObject([
            {
                name: "base_tool",
                description: "base_tool tool"
            },
            {
                name: "__pi_deferred_placeholder__"
            }
        ]);
        expect(payload.messages.at(-1)).toMatchObject({
            role: "system",
            content: [
                {
                    type: "tool_addition",
                    tool: {
                        type: "tool_definition",
                        definition: {
                            name: "base_tool",
                            description: "changed"
                        }
                    }
                }
            ]
        });
        expect(payload.messages.at(-1)?.content).toHaveLength(1);
    });
    test("sends the current Anthropic tool list without an initial tool", async ()=>{
        const payload = await capturePayload(anthropicNativeModel, {
            messages: [
                {
                    role: "system",
                    content: "base prompt",
                    timestamp: 0
                },
                {
                    role: "user",
                    content: "before",
                    timestamp: 1
                },
                {
                    role: "system",
                    content: "updated guidance",
                    toolsAdded: [
                        lateTool
                    ],
                    timestamp: 2
                }
            ]
        });
        expect(payload.betas ?? []).not.toContain("inline-tools-2026-09-15");
        expect(payload.tools).toMatchObject([
            {
                name: "late_tool",
                cache_control: {
                    type: "ephemeral"
                }
            }
        ]);
        expect(payload.tools?.[0]?.defer_loading).toBeUndefined();
        expect(payload.messages.at(-1)?.content.map((block)=>block.type)).toEqual([
            "text"
        ]);
    });
    test("holds an Anthropic update past an assistant message that converts to no blocks", async ()=>{
        const reply = (text, provider, api, model)=>({
                role: "assistant",
                content: [
                    {
                        type: "text",
                        text
                    }
                ],
                api,
                provider,
                model,
                usage: {
                    input: 0,
                    output: 0,
                    cacheRead: 0,
                    cacheWrite: 0,
                    totalTokens: 0,
                    cost: {
                        input: 0,
                        output: 0,
                        cacheRead: 0,
                        cacheWrite: 0,
                        total: 0
                    }
                },
                stopReason: "stop",
                timestamp: 3
            });
        const messages = [
            {
                role: "system",
                content: "base prompt",
                timestamp: 0
            },
            {
                role: "user",
                content: "hi",
                timestamp: 1
            },
            {
                role: "system",
                content: "updated guidance",
                timestamp: 2
            },
            reply("", "openai-codex", "openai-codex-responses", "gpt-x"),
            {
                role: "user",
                content: "again",
                timestamp: 4
            }
        ];
        const roles = (payload)=>payload.messages.map((message)=>message.role);
        const atEnd = await capturePayload(anthropicNativeModel, {
            messages
        });
        expect(roles(atEnd)).toEqual([
            "user",
            "user",
            "system"
        ]);
        const beforeAssistant = await capturePayload(anthropicNativeModel, {
            messages: [
                ...messages,
                reply("answer", anthropicNativeModel.provider, anthropicNativeModel.api, anthropicNativeModel.id),
                {
                    role: "user",
                    content: "third",
                    timestamp: 5
                }
            ]
        });
        expect(roles(beforeAssistant)).toEqual([
            "user",
            "user",
            "system",
            "assistant",
            "user"
        ]);
    });
    test("folds Anthropic updates into the system prompt without native support", async ()=>{
        const model = {
            ...modelBase,
            id: "claude-sonnet-4-5",
            name: "Claude Sonnet 4.5",
            api: "anthropic-messages",
            provider: "anthropic"
        };
        const payload = await capturePayload(model, context);
        expect(payload.betas ?? []).not.toContain("inline-tools-2026-09-15");
        expect(payload.system?.map((block)=>block.text)).toEqual([
            "base prompt\n\nupdated guidance\n\n<rules>\nnew rules\n</rules>"
        ]);
        expect(payload.tools?.map((value)=>value.name)).toEqual([
            "late_tool"
        ]);
        expect(payload.messages.map((message)=>message.role)).toEqual([
            "user"
        ]);
    });
    test("requires both Anthropic capabilities for native tool changes", async ()=>{
        const model = {
            ...modelBase,
            id: "claude-opus-5",
            name: "Claude Opus 5",
            api: "anthropic-messages",
            provider: "anthropic",
            compat: {
                supportsMidConvoToolChanges: true
            }
        };
        const payload = await capturePayload(model, context);
        expect(payload.betas ?? []).not.toContain("inline-tools-2026-09-15");
        expect(payload.tools?.map((value)=>value.name)).toEqual([
            "late_tool"
        ]);
        expect(payload.messages.map((message)=>message.role)).toEqual([
            "user"
        ]);
    });
    test("declares every OpenAI tool in additional_tools at its developer message", async ()=>{
        const payload = await capturePayload(additionalToolsModel, additionContext);
        expect(payload.tools).toBeUndefined();
        expect(payload.input.filter((item)=>item.type === "additional_tools").map((item)=>item.tools?.[0]?.name)).toEqual([
            "base_tool",
            "late_tool"
        ]);
        expect(payload.input.map((item)=>item.type ?? item.content)).toEqual([
            "additional_tools",
            "base prompt",
            expect.any(Array),
            expect.stringContaining("incremental tools update"),
            "additional_tools",
            "updated guidance"
        ]);
    });
    test("maps system-message additions into synthetic tool search", async ()=>{
        const model = {
            ...modelBase,
            id: "gpt-5.4",
            name: "GPT-5.4",
            api: "openai-responses",
            provider: "openai",
            compat: {
                supportsMidConvoSystemMessages: true,
                supportsToolSearch: true
            }
        };
        const payload = await capturePayload(model, additionContext);
        expect(payload.tools?.map((value)=>value.name)).toEqual([
            "base_tool"
        ]);
        expect(payload.input.map((item)=>item.type)).toContain("tool_search_call");
        expect(payload.input.find((item)=>item.type === "tool_search_output")?.tools?.map((value)=>value.name)).toEqual([
            "late_tool"
        ]);
    });
    test("folds OpenAI updates into the leading developer message without native support", async ()=>{
        const model = {
            ...modelBase,
            id: "gpt-4.1",
            name: "GPT-4.1",
            api: "openai-responses",
            provider: "openai",
            compat: {
                supportsAdditionalTools: true
            }
        };
        const payload = await capturePayload(model, context);
        expect(payload.tools?.map((value)=>value.name)).toEqual([
            "late_tool"
        ]);
        expect(payload.input.map((item)=>item.type ?? item.role)).toEqual([
            "developer",
            "user"
        ]);
        expect(payload.input[0]?.content).toBe("base prompt\n\nupdated guidance\n\n<rules>\nnew rules\n</rules>");
    });
    test("announces OpenAI removals as text", async ()=>{
        const payload = await capturePayload(additionalToolsModel, context);
        expect(payload.tools).toBeUndefined();
        expect(payload.input.filter((item)=>item.type === "additional_tools").map((item)=>item.tools?.[0]?.name)).toEqual([
            "base_tool",
            "late_tool"
        ]);
        const update = payload.input.at(-1)?.content;
        expect(update).toContain("updated guidance");
        expect(update).toContain("The following tools are no longer available. Do not call them:\n- base_tool");
    });
    test("redefines an OpenAI tool with additional_tools instead of announcing a removal", async ()=>{
        const payload = await capturePayload(additionalToolsModel, {
            messages: [
                {
                    role: "system",
                    content: "base prompt",
                    toolsAdded: [
                        baseTool
                    ],
                    timestamp: 0
                },
                {
                    role: "user",
                    content: "before",
                    timestamp: 1
                },
                {
                    role: "system",
                    content: "",
                    toolsRemoved: [
                        {
                            name: "base_tool"
                        }
                    ],
                    toolsAdded: [
                        {
                            ...baseTool,
                            description: "changed"
                        }
                    ],
                    timestamp: 2
                }
            ]
        });
        expect(payload.tools).toBeUndefined();
        expect(payload.input).toMatchObject([
            {
                type: "additional_tools",
                tools: [
                    {
                        name: "base_tool",
                        description: "base_tool tool"
                    }
                ]
            },
            {
                role: "developer",
                content: "base prompt"
            },
            {
                role: "user"
            },
            {
                role: "developer",
                content: expect.stringContaining("latest definition replaces the earlier one")
            },
            {
                type: "additional_tools",
                tools: [
                    {
                        name: "base_tool",
                        description: "changed"
                    }
                ]
            }
        ]);
        expect(payload.input).toHaveLength(5);
    });
    test("keeps the OpenAI request prefix across a removal and later loads", async ()=>{
        const payloads = await captureToolHistory(additionalToolsModel);
        for (const payload of payloads)expect(payload.tools).toBeUndefined();
        expectGrowingPrefix(payloads.map((payload)=>payload.input));
        const last = payloads.at(-1);
        expect(last?.input.filter((item)=>item.type === "additional_tools").map((item)=>item.tools?.map((t)=>t.name))).toEqual([
            [
                "base_tool",
                "drop_tool"
            ],
            [
                "late_tool"
            ],
            [
                "later_tool"
            ]
        ]);
        expect(last?.input.some((item)=>item.content?.includes("no longer available. Do not call them:\n- drop_tool"))).toBe(true);
        expect(last?.input.filter((item)=>item.content?.includes("incremental tools update")).map((item)=>item.content)).toEqual([
            expect.stringContaining("\nStill unavailable: drop_tool."),
            expect.stringContaining("\nStill unavailable: drop_tool.")
        ]);
    });
    test("stops listing a tool as unavailable once it is declared again", async ()=>{
        const payload = await capturePayload(additionalToolsModel, {
            messages: [
                {
                    role: "system",
                    content: "base prompt",
                    toolsAdded: [
                        baseTool,
                        dropTool
                    ],
                    timestamp: 0
                },
                {
                    role: "system",
                    content: "",
                    toolsRemoved: [
                        {
                            name: "drop_tool"
                        }
                    ],
                    timestamp: 1
                },
                {
                    role: "system",
                    content: "",
                    toolsAdded: [
                        dropTool
                    ],
                    timestamp: 2
                },
                {
                    role: "user",
                    content: "go",
                    timestamp: 3
                }
            ]
        });
        const notice = payload.input.find((item)=>item.content?.includes("incremental tools update"))?.content;
        expect(notice).toBeDefined();
        expect(notice).not.toContain("Still unavailable");
        expect(payload.input.at(-2)).toMatchObject({
            type: "additional_tools",
            tools: [
                {
                    name: "drop_tool"
                }
            ]
        });
    });
    test("does not list a tool as still unavailable before its removal is announced", async ()=>{
        const payload = await capturePayload(additionalToolsModel, {
            messages: [
                {
                    role: "system",
                    content: "base prompt",
                    toolsAdded: [
                        baseTool,
                        dropTool
                    ],
                    timestamp: 0
                },
                {
                    role: "system",
                    content: "",
                    toolsAdded: [
                        lateTool
                    ],
                    toolsRemoved: [
                        {
                            name: "drop_tool"
                        }
                    ],
                    timestamp: 1
                },
                {
                    role: "user",
                    content: "go",
                    timestamp: 2
                }
            ]
        });
        const [notice] = payload.input.slice(-4);
        expect(notice?.content).toContain("incremental tools update");
        expect(notice?.content).not.toContain("Still unavailable");
        expect(payload.input.slice(-3)).toMatchObject([
            {
                type: "additional_tools",
                tools: [
                    {
                        name: "late_tool"
                    }
                ]
            },
            {
                content: expect.stringContaining("no longer available. Do not call them:\n- drop_tool")
            },
            {
                role: "user"
            }
        ]);
    });
    test("keeps the OpenAI tool search prefix across loads after a removal", async ()=>{
        const model = {
            ...additionalToolsModel,
            compat: {
                supportsMidConvoSystemMessages: true,
                supportsToolSearch: true
            }
        };
        const [beforeRemoval, ...afterRemoval] = await captureToolHistory(model);
        expect(beforeRemoval?.tools?.map((value)=>value.name)).toEqual([
            "base_tool",
            "drop_tool"
        ]);
        for (const payload of afterRemoval)expect(payload.tools?.map((value)=>value.name)).toEqual([
            "base_tool"
        ]);
        expectGrowingPrefix(afterRemoval.map((payload)=>payload.input));
        expect(afterRemoval.at(-1)?.input.filter((item)=>item.type === "tool_search_output").map((item)=>item.tools?.[0]?.name)).toEqual([
            "late_tool",
            "later_tool"
        ]);
    });
    test("resolves the top-level tool boundary per transport", ()=>{
        const messages = [
            {
                role: "system",
                content: "base prompt",
                toolsAdded: [
                    baseTool,
                    dropTool
                ],
                timestamp: 0
            },
            {
                role: "system",
                content: "",
                toolsRemoved: [
                    {
                        name: "drop_tool"
                    }
                ],
                timestamp: 1
            },
            {
                role: "system",
                content: "",
                toolsAdded: [
                    dropTool
                ],
                timestamp: 2
            },
            {
                role: "system",
                content: "",
                toolsAdded: [
                    {
                        ...lateTool,
                        description: "x"
                    }
                ],
                timestamp: 3
            },
            {
                role: "system",
                content: "",
                toolsAdded: [
                    {
                        ...lateTool,
                        description: "y"
                    }
                ],
                timestamp: 4
            }
        ];
        expect(resolveTranscriptTools(messages.slice(0, 2), "additions")).toEqual({
            requestTools: [
                baseTool
            ],
            foldedSystemMessages: 2
        });
        expect(resolveTranscriptTools(messages.slice(0, 4), "additions")).toEqual({
            requestTools: [
                baseTool,
                dropTool
            ],
            foldedSystemMessages: 3
        });
        expect(resolveTranscriptTools(messages, "additions")).toEqual({
            requestTools: [
                baseTool,
                dropTool,
                {
                    ...lateTool,
                    description: "y"
                }
            ],
            foldedSystemMessages: 5
        });
        expect(resolveTranscriptTools(messages, "changes")).toEqual({
            requestTools: [],
            foldedSystemMessages: 0
        });
        expect(resolveTranscriptTools(messages, "none")).toEqual({
            requestTools: [
                baseTool,
                dropTool,
                {
                    ...lateTool,
                    description: "y"
                }
            ],
            foldedSystemMessages: 5
        });
    });
    test("anchors Kimi additions in tool-bearing system messages", async ()=>{
        const model = {
            ...modelBase,
            id: "kimi-k3",
            name: "Kimi K3",
            api: "openai-completions",
            provider: "moonshotai",
            compat: {
                supportsMidConvoSystemMessages: true,
                supportsMidConvoToolAdditions: true
            }
        };
        const payload = await capturePayload(model, additionContext);
        expect(payload.tools?.map((value)=>value.function?.name)).toEqual([
            "base_tool"
        ]);
        expect(payload.messages.find((message)=>message.tools)?.tools?.map((value)=>value.function?.name)).toEqual([
            "late_tool"
        ]);
        expect(payload.messages.filter((message)=>message.role === "system").map((message)=>message.content)).toEqual([
            "base prompt",
            undefined,
            "updated guidance"
        ]);
    });
    test("keeps the Kimi prefix across loads after a removal", async ()=>{
        const [beforeRemoval, ...afterRemoval] = await captureToolHistory(getModel("kimi-coding", "k3"));
        expect(beforeRemoval?.tools?.map((value)=>value.function?.name)).toEqual([
            "base_tool",
            "drop_tool"
        ]);
        for (const payload of afterRemoval){
            expect(payload.tools?.map((value)=>value.function?.name)).toEqual([
                "base_tool"
            ]);
        }
        expectGrowingPrefix(afterRemoval.map((payload)=>payload.messages));
        expect(afterRemoval.at(-1)?.messages.filter((message)=>message.tools).map((message)=>message.tools?.[0]?.function?.name)).toEqual([
            "late_tool",
            "later_tool"
        ]);
    });
    test.each([
        "k3",
        "k3-256k",
        "kimi-for-coding"
    ])("anchors additions for Kimi Coding %s", async (modelId)=>{
        const payload = await capturePayload(getModel("kimi-coding", modelId), additionContext);
        expect(payload.tools?.map((value)=>value.function?.name)).toEqual([
            "base_tool"
        ]);
        expect(payload.messages.find((message)=>message.tools)?.tools?.map((value)=>value.function?.name)).toEqual([
            "late_tool"
        ]);
    });
    test("keeps Kimi Coding Highspeed additions in top-level tools", async ()=>{
        const payload = await capturePayload(getModel("kimi-coding", "kimi-for-coding-highspeed"), additionContext);
        expect(payload.tools?.map((value)=>value.function?.name)).toEqual([
            "base_tool",
            "late_tool"
        ]);
        expect(payload.messages.some((message)=>message.tools !== undefined)).toBe(false);
    });
    test("keeps Kimi K2 system text inline without dynamic tool messages", async ()=>{
        const model = {
            ...modelBase,
            id: "kimi-k2.7-code",
            name: "Kimi K2.7 Code",
            api: "openai-completions",
            provider: "moonshotai",
            compat: {
                supportsMidConvoSystemMessages: true
            }
        };
        const payload = await capturePayload(model, additionContext);
        expect(payload.tools?.map((value)=>value.function?.name)).toEqual([
            "base_tool",
            "late_tool"
        ]);
        expect(payload.messages.some((message)=>message.tools !== undefined)).toBe(false);
        expect(payload.messages.filter((message)=>message.role === "system").map((message)=>message.content)).toEqual([
            "base prompt",
            "updated guidance"
        ]);
    });
    test("folds OpenAI-compatible updates into the system prompt without native support", async ()=>{
        const model = {
            ...modelBase,
            id: "custom-model",
            name: "Custom model",
            api: "openai-completions",
            provider: "custom-provider",
            reasoning: false
        };
        const payload = await capturePayload(model, context);
        expect(payload.tools?.map((value)=>value.function?.name)).toEqual([
            "late_tool"
        ]);
        expect(payload.messages.map((message)=>message.role)).toEqual([
            "system",
            "user"
        ]);
        expect(payload.messages[0]?.content).toBe("base prompt\n\nupdated guidance\n\n<rules>\nnew rules\n</rules>");
    });
});

import {run} from "./shim.mjs";import fs from "node:fs";await run("C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6\\evidence\\transcript-official-v3.json");fs.writeFileSync("C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6\\evidence\\transcript-payloads-v3.json",JSON.stringify(globalThis.__captures,null,2));