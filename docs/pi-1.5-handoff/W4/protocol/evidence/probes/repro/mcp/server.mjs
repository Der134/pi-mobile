// W4 P-C 探针用最小 MCP stdio server：记录引擎实际发来的 JSON-RPC 方法，证明
// mcp.json 被解析并真正建立 stdio 连接；不联网、不读用户数据。
import fs from 'node:fs';
const marker = process.env.W4_MARKER;
const log = (o) => { try { fs.appendFileSync(marker, JSON.stringify(o) + '\n'); } catch {} };
let buf = '';
function reply(id, result) { process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n'); }
process.stdin.setEncoding('utf8');
process.stdin.on('data', (d) => {
  buf += d;
  let idx;
  while ((idx = buf.indexOf('\n')) >= 0) {
    const line = buf.slice(0, idx).trim();
    buf = buf.slice(idx + 1);
    if (!line) continue;
    let msg; try { msg = JSON.parse(line); } catch { log({ badJson: line.slice(0, 100) }); continue; }
    log({ method: msg.method, id: msg.id ?? null });
    if (msg.method === 'initialize') reply(msg.id, { protocolVersion: '2024-11-05', capabilities: { tools: {} }, serverInfo: { name: 'w4probe', version: '0.0.1' } });
    else if (msg.method === 'tools/list') reply(msg.id, { tools: [{ name: 'w4_echo', description: 'echo probe', inputSchema: { type: 'object', properties: { x: { type: 'string' } } } }] });
    else if (msg.method === 'tools/call') reply(msg.id, { content: [{ type: 'text', text: 'w4-echo-ok' }], isError: false });
    else if (msg.id !== undefined && msg.method !== 'notifications/initialized') reply(msg.id, {});
  }
});
process.stdin.on('end', () => process.exit(0));
