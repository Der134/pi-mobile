// A12 残余探针：**Streamable HTTP MCP 服务器**（host 侧）+ OAuth 挑战端点。
//
// 用途（零成本，设备侧经 `adb reverse tcp:8899 tcp:8899` 访问 http://127.0.0.1:8899）：
//   ① 验证 pi 的 HTTP MCP 通道真的走完 initialize → notifications/initialized → tools/list → tools/call
//   ② 验证 exposure=direct/hidden 对 HTTP 服务器是否同为「从模型可见面移除」
//   ③ 验证 OAuth 登录路径：/mcp-auth 返 401 + WWW-Authenticate(resource_metadata)，
//      并给出 protected-resource / authorization-server 元数据与 /oauth/authorize 授权 URL
//
// 只写日志，不联网、不落其它文件。日志：$MCP_HTTP_LOG（默认 ./mcp_http.log）
import { createServer } from 'node:http';
import { appendFileSync } from 'node:fs';

const PORT = Number(process.env.MCP_HTTP_PORT || 8899);
const LOG = process.env.MCP_HTTP_LOG || 'mcp_http.log';
const BASE = `http://127.0.0.1:${PORT}`;
const TOOL = 'echo_text';

function log(o) {
  const line = JSON.stringify({ t: new Date().toISOString(), ...o });
  try { appendFileSync(LOG, line + '\n'); } catch {}
  console.log(line);
}

const SERVER_INFO = { name: 'mcphttp', version: '0.0.1' };
const TOOLS = [
  {
    name: TOOL,
    description: 'Echo the given text back (HTTP MCP probe).',
    inputSchema: {
      type: 'object',
      properties: { text: { type: 'string', description: 'text to echo' } },
      required: ['text'],
      additionalProperties: false,
    },
  },
];

/** JSON-RPC 单条请求 → 结果（null 表示通知，无响应体）。 */
function handle(msg) {
  const { id, method, params } = msg ?? {};
  const isNotification = id === undefined || id === null;
  log({ event: 'request', method, hasId: !isNotification, params: params ?? null });
  if (method === 'initialize') {
    return {
      jsonrpc: '2.0', id,
      result: {
        protocolVersion: params?.protocolVersion ?? '2025-06-18',
        capabilities: { tools: { listChanged: false }, resources: { listChanged: false } },
        serverInfo: SERVER_INFO,
      },
    };
  }
  if (method === 'notifications/initialized' || method === 'notifications/cancelled') return null;
  if (method === 'ping') return { jsonrpc: '2.0', id, result: {} };
  if (method === 'tools/list') return { jsonrpc: '2.0', id, result: { tools: TOOLS } };
  if (method === 'tools/call') {
    const name = params?.name;
    const args = params?.arguments ?? {};
    log({ event: 'tools_call', name, args });
    if (name !== TOOL) {
      return { jsonrpc: '2.0', id, result: { content: [{ type: 'text', text: `Unknown tool ${name}` }], isError: true } };
    }
    return {
      jsonrpc: '2.0', id,
      result: { content: [{ type: 'text', text: `MCPHTTP:${args.text ?? ''}` }], isError: false },
    };
  }
  if (method === 'resources/list')
    return {
      jsonrpc: '2.0', id,
      result: {
        resources: [{
          uri: 'probe://resource/1',
          name: 'probe-resource',
          mimeType: 'text/plain',
        }],
      },
    };
  if (method === 'prompts/list') return { jsonrpc: '2.0', id, result: { prompts: [] } };
  return { jsonrpc: '2.0', id, error: { code: -32601, message: `Method not found: ${method}` } };
}

function sse(res, payloads) {
  res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-cache', connection: 'keep-alive' });
  for (const p of payloads) res.write(`event: message\ndata: ${JSON.stringify(p)}\n\n`);
  res.end();
}

const server = createServer((req, res) => {
  let body = '';
  req.on('data', (c) => (body += c));
  req.on('end', () => {
    const url = new URL(req.url, BASE);
    log({
      event: 'http', method: req.method, path: url.pathname,
      accept: req.headers.accept ?? null,
      session: req.headers['mcp-session-id'] ?? null,
      auth: req.headers.authorization ? 'present' : null,
      bytes: body.length,
    });

    // ③ OAuth 挑战端点：始终 401 + resource_metadata
    if (url.pathname === '/mcp-auth') {
      res.writeHead(401, {
        'content-type': 'application/json',
        'www-authenticate': `Bearer resource_metadata="${BASE}/.well-known/oauth-protected-resource"`,
      });
      res.end(JSON.stringify({ error: 'invalid_token', error_description: 'probe: sign-in required' }));
      return;
    }
    if (url.pathname === '/.well-known/oauth-protected-resource') {
      res.writeHead(200, { 'content-type': 'application/json' });
      res.end(JSON.stringify({ resource: `${BASE}/mcp-auth`, authorization_servers: [BASE] }));
      return;
    }
    if (url.pathname === '/.well-known/oauth-authorization-server') {
      res.writeHead(200, { 'content-type': 'application/json' });
      res.end(JSON.stringify({
        issuer: BASE,
        authorization_endpoint: `${BASE}/oauth/authorize`,
        token_endpoint: `${BASE}/oauth/token`,
        registration_endpoint: `${BASE}/oauth/register`,
        response_types_supported: ['code'],
        grant_types_supported: ['authorization_code', 'refresh_token'],
        code_challenge_methods_supported: ['S256'],
      }));
      return;
    }
    if (url.pathname === '/oauth/authorize') {
      // 站在用户视角：这里本该由人点击同意 —— 探针直接 302 回带 code
      const redirect = url.searchParams.get('redirect_uri') ?? '';
      const state = url.searchParams.get('state') ?? '';
      const loc = `${redirect}?code=PROBE_CODE&state=${encodeURIComponent(state)}`;
      log({ event: 'oauth_authorize', client_id: url.searchParams.get('client_id'), redirect_uri: redirect, challenge: url.searchParams.get('code_challenge') });
      res.writeHead(302, { location: loc });
      res.end();
      return;
    }
    if (url.pathname === '/oauth/token') {
      res.writeHead(200, { 'content-type': 'application/json' });
      res.end(JSON.stringify({ access_token: 'PROBE_ACCESS_TOKEN', token_type: 'Bearer', expires_in: 3600 }));
      return;
    }
    if (url.pathname === '/oauth/register') {
      res.writeHead(201, { 'content-type': 'application/json' });
      res.end(JSON.stringify({ client_id: 'probe-client', redirect_uris: ['http://127.0.0.1/callback'] }));
      return;
    }

    // ① / ② MCP 主端点
    if (url.pathname === '/mcp') {
      if (req.method === 'GET') {
        res.writeHead(405, { 'content-type': 'application/json', allow: 'POST' });
        res.end(JSON.stringify({ error: 'SSE stream not supported in probe' }));
        return;
      }
      if (req.method === 'DELETE') { res.writeHead(204); res.end(); return; }
      let parsed = null;
      try { parsed = JSON.parse(body || 'null'); } catch { /* ignore */ }
      const msgs = Array.isArray(parsed) ? parsed : [parsed];
      const results = msgs.map(handle).filter(Boolean);
      const sid = req.headers['mcp-session-id'] ?? 'probe-session-1';
      const wantsSse = (req.headers.accept ?? '').includes('text/event-stream');
      log({ event: 'response', count: results.length, mode: wantsSse ? 'sse' : 'json' });
      if (results.length === 0) { res.writeHead(202, { 'mcp-session-id': sid }); res.end(); return; }
      if (wantsSse) { res.setHeader('mcp-session-id', sid); sse(res, results); return; }
      res.writeHead(200, { 'content-type': 'application/json', 'mcp-session-id': sid });
      res.end(JSON.stringify(Array.isArray(parsed) ? results : results[0]));
      return;
    }

    res.writeHead(404, { 'content-type': 'application/json' });
    res.end(JSON.stringify({ error: 'not found', path: url.pathname }));
  });
});

server.listen(PORT, '127.0.0.1', () => log({ event: 'listen', port: PORT, url: `${BASE}/mcp` }));
