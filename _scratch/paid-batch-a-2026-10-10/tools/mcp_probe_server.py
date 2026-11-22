# -*- coding: utf-8 -*-
"""最小 MCP Streamable-HTTP 探针服务器（零依赖，标准库）。

用途：给平板上的 PiPocket 提供一个**真实可连**的 MCP HTTP 端点，验证
① App「添加 Server」写 mcp.json ② 引擎真实握手 ③ 删除后配置还原。

实现 MCP JSON-RPC：initialize / notifications/initialized / tools/list / tools/call。
监听 127.0.0.1:8899（配合 `adb reverse tcp:8899 tcp:8899` 供设备访问）。
"""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8899
LOG = []

TOOLS = [{
    'name': 'echo_probe',
    'description': '回显给定文本（PiPocket MCP HTTP 探针）',
    'inputSchema': {'type': 'object', 'properties': {'text': {'type': 'string'}}, 'required': ['text']},
}]


def rpc_result(method, params, req_id):
    if method == 'initialize':
        return {'protocolVersion': '2024-11-05',
                'capabilities': {'tools': {'listChanged': False}},
                'serverInfo': {'name': 'pipocket-probe', 'version': '1.0.0'}}
    if method == 'tools/list':
        return {'tools': TOOLS}
    if method == 'tools/call':
        args = (params or {}).get('arguments') or {}
        txt = args.get('text', '(empty)')
        return {'content': [{'type': 'text', 'text': 'MCPPROBE:%s' % txt}], 'isError': False}
    if method == 'ping':
        return {}
    return None


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        line = '%s - %s' % (self.address_string(), fmt % args)
        LOG.append(line)
        print(line, flush=True)

    def _send(self, code, payload=None, ctype='application/json'):
        body = b'' if payload is None else json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        # MCP 客户端可能先 GET 探测（SSE）；返回 405 让它走 POST
        print('GET %s' % self.path, flush=True)
        self._send(405, {'error': 'use POST /mcp'})

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        raw = self.rfile.read(n).decode('utf-8', 'replace')
        print('POST %s << %s' % (self.path, raw[:400]), flush=True)
        try:
            msg = json.loads(raw)
        except Exception as e:
            self._send(400, {'jsonrpc': '2.0', 'error': {'code': -32700, 'message': str(e)}, 'id': None})
            return
        msgs = msg if isinstance(msg, list) else [msg]
        out = []
        for m in msgs:
            method = m.get('method')
            req_id = m.get('id')
            if req_id is None:                      # 通知（notifications/initialized 等）→ 202 空体
                continue
            res = rpc_result(method, m.get('params'), req_id)
            if res is None:
                out.append({'jsonrpc': '2.0', 'id': req_id,
                            'error': {'code': -32601, 'message': 'method not found: %s' % method}})
            else:
                out.append({'jsonrpc': '2.0', 'id': req_id, 'result': res})
        if not out:
            self.send_response(202)
            self.send_header('Content-Length', '0')
            self.end_headers()
            return
        self._send(200, out[0] if not isinstance(msg, list) else out,
                   ctype='application/json')


def main():
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    print('MCP probe listening on http://127.0.0.1:%d/mcp' % PORT, flush=True)
    srv.serve_forever()


if __name__ == '__main__':
    main()
