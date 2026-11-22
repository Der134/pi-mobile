// 一次性探针：OpenAI 兼容 mock provider —— 记录 pi 实际发出的请求（用于 A/B 观测活跃工具与 prompt 体量）。
// 只写日志到 /data/local/tmp/u9probe/mock-req.jsonl，不联网、不落其他文件。
import { createServer } from 'node:http';
import { appendFileSync } from 'node:fs';

const LOG = process.env.MOCK_LOG || '/data/local/tmp/u9probe/mock-req.jsonl';

function summarize(payload) {
  const tools = Array.isArray(payload.tools) ? payload.tools : [];
  const toolNames = tools.map((t) => t?.function?.name ?? t?.name ?? '?');
  const msgs = Array.isArray(payload.messages) ? payload.messages : [];
  const sys = msgs.filter((m) => m.role === 'system').map((m) => m.content ?? '');
  const sysText = sys.map((c) => (typeof c === 'string' ? c : JSON.stringify(c))).join('\n');
  return {
    url: '/v1/chat/completions',
    model: payload.model,
    stream: payload.stream,
    bodyBytes: Buffer.byteLength(JSON.stringify(payload)),
    toolCount: tools.length,
    toolNames,
    systemPromptBytes: Buffer.byteLength(sysText),
    systemMentionsCodemode: sysText.includes('codemode'),
    messageCount: msgs.length,
  };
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
    if (payload.stream === false) {
      res.writeHead(200, { 'content-type': 'application/json' });
      res.end(
        JSON.stringify({
          id: 'mock-1',
          object: 'chat.completion',
          created: 0,
          model,
          choices: [
            { index: 0, message: { role: 'assistant', content: 'MOCK_OK' }, finish_reason: 'stop' },
          ],
          usage: { prompt_tokens: 1, completion_tokens: 1, total_tokens: 2 },
        }),
      );
      return;
    }
    res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-cache' });
    const chunk = (delta, finish = null) =>
      `data: ${JSON.stringify({
        id: 'mock-1',
        object: 'chat.completion.chunk',
        created: 0,
        model,
        choices: [{ index: 0, delta, finish_reason: finish }],
      })}\n\n`;
    res.write(chunk({ role: 'assistant', content: 'MOCK_OK' }));
    res.write(chunk({}, 'stop'));
    res.write(
      `data: ${JSON.stringify({
        id: 'mock-1',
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
}).listen(8788, '127.0.0.1', () => console.log('mock listening on 127.0.0.1:8788'));
