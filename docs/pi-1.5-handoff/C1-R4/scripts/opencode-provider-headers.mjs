import { describe, expect, it } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/shim.mjs";
import { fauxAssistantMessage } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/providers/faux.js";
import { withOpenCodeSessionHeader } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/providers/opencode-headers.js";
import { AssistantMessageEventStream } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/utils/event-stream.js";
import { normalizeContext } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/utils/transcript.js";
const model = {
    id: "test-model",
    name: "Test model",
    api: "test-api",
    provider: "opencode",
    baseUrl: "https://opencode.ai/zen/v1",
    reasoning: false,
    input: [
        "text"
    ],
    cost: {
        input: 0,
        output: 0,
        cacheRead: 0,
        cacheWrite: 0
    },
    contextWindow: 1000,
    maxTokens: 100
};
const context = normalizeContext({
    messages: [
        {
            role: "user",
            content: "hi",
            timestamp: 0
        }
    ]
});
function completedStream() {
    const stream = new AssistantMessageEventStream();
    const message = fauxAssistantMessage("ok");
    stream.push({
        type: "start",
        partial: message
    });
    stream.push({
        type: "done",
        reason: "stop",
        message
    });
    stream.end(message);
    return stream;
}
function recordingStreams(capture) {
    return {
        stream: (_model, _context, options)=>{
            capture(options);
            return completedStream();
        },
        streamSimple: (_model, _context, options)=>{
            capture(options);
            return completedStream();
        }
    };
}
describe("OpenCode provider headers", ()=>{
    it.each([
        "stream",
        "streamSimple"
    ])("maps sessionId for %s requests even without cache retention", (method)=>{
        let captured;
        const streams = withOpenCodeSessionHeader(recordingStreams((options)=>{
            captured = options;
        }));
        streams[method](model, context, {
            sessionId: "conversation-1",
            cacheRetention: "none"
        });
        expect(captured?.headers).toEqual({
            "x-opencode-session": "conversation-1"
        });
    });
    it.each([
        {
            headers: {
                "X-OpenCode-Session": "caller-value"
            },
            expected: {
                "X-OpenCode-Session": "caller-value"
            }
        },
        {
            headers: {
                "X-OpenCode-Session": null
            },
            expected: {
                "X-OpenCode-Session": null
            }
        }
    ])("preserves a case-insensitive caller override", ({ headers, expected })=>{
        let captured;
        const streams = withOpenCodeSessionHeader(recordingStreams((options)=>{
            captured = options;
        }));
        streams.streamSimple(model, context, {
            sessionId: "generated-value",
            headers
        });
        expect(captured?.headers).toEqual(expected);
    });
    it("does not fabricate a session header when sessionId is absent", ()=>{
        let captured;
        const streams = withOpenCodeSessionHeader(recordingStreams((options)=>{
            captured = options;
        }));
        streams.streamSimple(model, context, {
            headers: {
                "x-custom": "value"
            }
        });
        expect(captured?.headers).toEqual({
            "x-custom": "value"
        });
    });
});

import {run} from "./shim.mjs";await run("C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6\\evidence\\opencode-provider-headers-official.json");