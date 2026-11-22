// A12/B11 探针：最小 MCP stdio 服务器（newline-delimited JSON-RPC 2.0）。
// 用途：零成本造出「真实 MCP 工具调用」，用来验证 ① pi 真的会拉起 mcp 服务器并暴露工具
//       ② exposure=hidden 是否真的让工具消失 ③ 工具调用/回执的真实形状（App 侧「入参条」渲染的输入）。
// 只写日志到 /data/local/tmp/u9probe/mcpmock/mock.log，不联网、不落其他文件。
import { appendFileSync } from 'node:fs';

const LOG = '/data/local/tmp/u9probe/mcpmock/mock.log';
const TOOL = 'echo_text';
function log(o) {
  try {
    appendFileSync(LOG, JSON.stringify({ t: new Date().toISOString(), ...o }) + '\n');
  } catch {}
}
function send(o) {
  process.stdout.write(JSON.stringify(o) + '\n');
}

let buf = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => {
  buf += chunk;
  let i;
  while ((i = buf.indexOf('\n')) >= 0) {
    const line = buf.slice(0, i).trim();
    buf = buf.slice(i + 1);
    if (!line) continue;
    let msg;
    try {
      msg = JSON.parse(line);
    } catch (e) {
      log({ event: 'parse_error', line: line.slice(0, 200) });
      continue;
    }
    handle(msg);
  }
});
process.stdin.on('end', () => {
  log({ event: 'stdin_end' });
  process.exit(0);
});

function handle(msg) {
  const { id, method, params } = msg;
  log({ event: 'request', method, hasId: id !== undefined, params: params ? Object.keys(params) : [] });
  if (method === 'initialize') {
    send({
      jsonrpc: '2.0',
      id,
      result: {
        protocolVersion: '2024-11-05',
        capabilities: { tools: {} },
        serverInfo: { name: 'mcpmock', version: '0.0.1' },
      },
    });
    return;
  }
  if (method === 'notifications/initialized' || method === 'initialized') return; // 通知无回执
  if (method === 'tools/list') {
    send({
      jsonrpc: '2.0',
      id,
      result: {
        tools: [
          {
            name: TOOL,
            description: 'Echo text back with a MCPMOCK prefix (A12/B11 probe)',
            inputSchema: {
              type: 'object',
              properties: { text: { type: 'string', description: 'text to echo' } },
              required: ['text'],
            },
          },
        ],
      },
    });
    return;
  }
  if (method === 'tools/call') {
    const nm = params?.name;
    const args = params?.arguments ?? {};
    log({ event: 'tools_call', name: nm, args });
    if (nm !== TOOL) {
      send({ jsonrpc: '2.0', id, result: { content: [{ type: 'text', text: 'unknown tool: ' + nm }], isError: true } });
      return;
    }
    send({
      jsonrpc: '2.0',
      id,
      result: { content: [{ type: 'text', text: 'MCPMOCK:' + String(args.text ?? '') }], isError: false },
    });
    return;
  }
  if (id !== undefined) {
    send({ jsonrpc: '2.0', id, error: { code: -32601, message: 'method not found: ' + method } });
  }
}
