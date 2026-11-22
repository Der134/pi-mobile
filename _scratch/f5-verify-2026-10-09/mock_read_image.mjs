// ISSUE-085（F5）一次性探针：OpenAI 兼容 mock —— 第一轮让 pi **调 `read` 工具读图片**，
// 后续轮返回纯文本。目的是在**零真实调用**（假 key + 本机 mock）下产出「含真实 image 块」的会话文件。
//
// 用法（设备侧）：<nativeLibDir>/arm64/libnode.so mock_read_image.mjs
// 只写日志到 /data/local/tmp/u9probe/mock-f5.jsonl，不联网、不落其他文件。
import { createServer } from 'node:http';
import { appendFileSync } from 'node:fs';

const LOG = process.env.MOCK_LOG || '/data/local/tmp/u9probe/mock-f5.jsonl';
const IMG = process.env.MOCK_IMAGE || '/sdcard/Download/f5pic.png';
let calls = 0;

function hasToolResult(payload) {
  return (payload.messages ?? []).some((m) => m.role === 'tool' || m.role === 'toolResult');
}

function summarize(payload) {
  const msgs = Array.isArray(payload.messages) ? payload.messages : [];
  return {
    n: ++calls,
    model: payload.model,
    stream: payload.stream,
    messageRoles: msgs.map((m) => m.role),
    sawToolResult: hasToolResult(payload),
    bodyBytes: Buffer.byteLength(JSON.stringify(payload)),
  };
}

function chunk(model, delta, finish = null) {
  return `data: ${JSON.stringify({
    id: 'mock-f5',
    object: 'chat.completion.chunk',
    created: 0,
    model,
    choices: [{ index: 0, delta, finish_reason: finish }],
  })}\n\n`;
}

createServer((req, res) => {
  let body = '';
  req.on('data', (c) => (body += c));
  req.on('end', () => {
    let payload = {};
    try {
      payload = JSON.parse(body || '{}');
    } catch {
      /* 非 JSON 也照常回 */
    }
    try {
      appendFileSync(LOG, JSON.stringify(summarize(payload)) + '\n');
    } catch {
      /* 日志失败不影响回包 */
    }
    const model = payload.model || 'mock';
    const wantTool = !hasToolResult(payload); // 第一轮：让它调 read 工具

    res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-cache' });
    if (wantTool) {
      res.write(
        chunk(model, {
          role: 'assistant',
          content: null,
          tool_calls: [
            {
              index: 0,
              id: 'call_f5_1',
              type: 'function',
              function: { name: 'read', arguments: '' },
            },
          ],
        }),
      );
      res.write(
        chunk(model, {
          tool_calls: [{ index: 0, function: { arguments: JSON.stringify({ path: IMG }) } }],
        }),
      );
      res.write(chunk(model, {}, 'tool_calls'));
    } else {
      res.write(chunk(model, { role: 'assistant', content: 'MOCK_F5_TOOL_DONE' }));
      res.write(chunk(model, {}, 'stop'));
    }
    res.write(
      `data: ${JSON.stringify({
        id: 'mock-f5',
        object: 'chat.completion.chunk',
        created: 0,
        model,
        choices: [],
        usage: { prompt_tokens: 1, completion_tokens: 1, total_tokens: 2 },
      })}\n\n`,
    );
    res.write('data: [DONE]\n\n');
    res.end();
  });
}).listen(8788, '127.0.0.1', () => console.log('mock-f5 listening on 127.0.0.1:8788'));
