// A12/B11 探针：OpenAI 兼容 mock —— 第一轮回一个 **MCP 工具调用**，后续轮回纯文本。
// 目的：零成本让 pi 真的去调 `mcp__mcpmock__echo_text`（从而拉起本地 MCP stdio 服务器、产出真实工具回执）。
import { createServer } from 'node:http';
import { appendFileSync } from 'node:fs';

const LOG = process.env.MOCK_LOG || '/data/local/tmp/u9probe/mockmcp-req.jsonl';
const TOOL = process.env.MOCK_TOOL || 'mcp__mcpmock__echo_text';
const ARGS = process.env.MOCK_ARGS || JSON.stringify({ text: 'A12PROBE' });
let calls = 0;

function hasToolResult(p) {
  return (p.messages ?? []).some((m) => m.role === 'tool' || m.role === 'toolResult');
}
function chunk(model, delta, finish = null) {
  return `data: ${JSON.stringify({ id: 'mock-mcp', object: 'chat.completion.chunk', created: 0, model, choices: [{ index: 0, delta, finish_reason: finish }] })}\n\n`;
}

createServer((req, res) => {
  let body = '';
  req.on('data', (c) => (body += c));
  req.on('end', () => {
    let p = {};
    try { p = JSON.parse(body || '{}'); } catch {}
    const first = !hasToolResult(p);
    try {
      appendFileSync(LOG, JSON.stringify({
        n: ++calls, model: p.model, first,
        roles: (p.messages ?? []).map((m) => m.role),
        toolNames: (p.tools ?? []).map((t) => t?.function?.name ?? t?.name).slice(0, 40),
      }) + '\n');
    } catch {}
    const model = p.model || 'mock';
    res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-cache' });
    if (first) {
      res.write(chunk(model, { role: 'assistant', content: null, tool_calls: [{ index: 0, id: 'call_mcp_1', type: 'function', function: { name: TOOL, arguments: '' } }] }));
      res.write(chunk(model, { tool_calls: [{ index: 0, function: { arguments: ARGS } }] }));
      res.write(chunk(model, {}, 'tool_calls'));
    } else {
      res.write(chunk(model, { role: 'assistant', content: 'MOCK_MCP_DONE' }));
      res.write(chunk(model, {}, 'stop'));
    }
    res.write(`data: ${JSON.stringify({ id: 'mock-mcp', object: 'chat.completion.chunk', created: 0, model, choices: [], usage: { prompt_tokens: 1, completion_tokens: 1, total_tokens: 2 } })}\n\n`);
    res.write('data: [DONE]\n\n');
    res.end();
  });
}).listen(8788, '127.0.0.1', () => console.log('mock-mcp listening on 127.0.0.1:8788'));
