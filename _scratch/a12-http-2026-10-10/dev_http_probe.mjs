// 设备侧探针：验证「设备 → adb reverse → host HTTP MCP」链路本身是通的。
// 只发一次 initialize + tools/list，打印结果（不写文件）。
const BASE = process.env.MCP_BASE || 'http://127.0.0.1:8899/mcp';
async function rpc(body) {
  const r = await fetch(BASE, {
    method: 'POST',
    headers: { 'content-type': 'application/json', accept: 'application/json, text/event-stream' },
    body: JSON.stringify(body),
  });
  const text = await r.text();
  return { status: r.status, contentType: r.headers.get('content-type'), text };
}
const out = {};
try {
  const init = await rpc({ jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'devprobe', version: '1' } } });
  out.initialize = { status: init.status, contentType: init.contentType, body: init.text.slice(0, 240) };
  const list = await rpc({ jsonrpc: '2.0', id: 2, method: 'tools/list', params: {} });
  out.toolsList = { status: list.status, body: list.text.slice(0, 300) };
  const call = await rpc({ jsonrpc: '2.0', id: 3, method: 'tools/call', params: { name: 'echo_text', arguments: { text: 'DEVLINK' } } });
  out.toolsCall = { status: call.status, body: call.text.slice(0, 300) };
} catch (e) {
  out.error = String(e && e.message ? e.message : e);
}
console.log('DEV_HTTP_PROBE ' + JSON.stringify(out));
