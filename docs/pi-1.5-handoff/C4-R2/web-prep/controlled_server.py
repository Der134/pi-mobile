"""Loopback-only deterministic OpenAI chat SSE + SearXNG/page fixture. No upstream calls."""
import argparse
import hashlib
import json
import pathlib
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = '<html><head><title>C4 controlled source</title></head><body><article><h1>C4 local evidence</h1><p>The fixture marker is C4-LOCAL-731. This sentence belongs to a controlled local sample, not a public search result.</p><p>Search and source checks use this paragraph through the fixed web-access package.</p></article></body></html>'


def make_server(port, output):
    lock = threading.Lock()
    output.mkdir(parents=True, exist_ok=True)

    def record(kind, value):
        with lock:
            with (output/'requests.jsonl').open('a', encoding='utf-8') as log:
                log.write(json.dumps({'at':time.time(),'kind':kind,**value},ensure_ascii=False)+'\n')

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def send_json(self, data, status=200):
            raw = json.dumps(data).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            parsed = urllib.parse.urlsplit(self.path)
            record('http-get', {'path':parsed.path,'query':parsed.query})
            if parsed.path == '/search':
                query = urllib.parse.parse_qs(parsed.query).get('q',[''])[0]
                self.send_json({'query':query,'results':[{'url':f'http://127.0.0.1:{self.server.server_port}/article',
                    'title':'C4 controlled source','content':'The C4 controlled source states the fixture marker is C4-LOCAL-731.',
                    'engine':'fixture','score':1}]})
            elif parsed.path in ('/article','/page.html'):
                raw = PAGE.encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type','text/html; charset=utf-8')
                self.send_header('Content-Length',str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            else:
                self.send_json({'error':'Unknown controlled fixture route'},404)

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get('Content-Length','0')))
            data = json.loads(body)
            if self.path not in ('/v1/chat/completions','/chat/completions'):
                self.send_json({'error':{'message':'Fixture implements chat/completions only; use existing openai-completions probe model'}},404)
                return
            # Only the actual tool-result history advances this deterministic model.
            completed = sum(message.get('role') == 'tool' for message in data.get('messages',[]))
            calls = [('fetch_content',{'url':f'http://127.0.0.1:{self.server.server_port}/article'}),
                     ('web_search',{'query':'C4 controlled fixture','provider':'searxng'}),
                     ('source_check',{'claim':'The fixture marker is C4-LOCAL-731.','provider':'searxng','fetchContent':True})]
            record('model-request', {'path':self.path,'requestSha256':hashlib.sha256(body).hexdigest(),
                                     'completedToolMessages':completed,'body':data})
            model = data.get('model','probe-c4-r2-model')
            content = {'role':'assistant'}
            finish = 'stop'
            if completed < len(calls):
                name, arguments = calls[completed]
                content['tool_calls'] = [{'index':0,'id':f'call_probeC4_web_{completed}','type':'function',
                                         'function':{'name':name,'arguments':json.dumps(arguments)}}]
                finish = 'tool_calls'
            else:
                content['content'] = 'probe-C4-web-complete: controlled local fetch/search/source passages returned; review citations manually.'
            self.send_response(200)
            self.send_header('Content-Type','text/event-stream')
            self.send_header('Cache-Control','no-cache')
            self.send_header('Connection','close')
            self.end_headers()
            chunks = [{'id':'chatcmpl-probe-C4','object':'chat.completion.chunk','created':int(time.time()),'model':model,
                       'choices':[{'index':0,'delta':content,'finish_reason':None}]},
                      {'id':'chatcmpl-probe-C4','object':'chat.completion.chunk','created':int(time.time()),'model':model,
                       'choices':[{'index':0,'delta':{},'finish_reason':finish}],
                       'usage':{'prompt_tokens':0,'completion_tokens':0,'total_tokens':0}}]
            for chunk in chunks:
                self.wfile.write(('data: '+json.dumps(chunk)+'\n\n').encode('utf-8'))
                self.wfile.flush()
            self.wfile.write(b'data: [DONE]\n\n')
            self.wfile.flush()
            self.close_connection = True
            record('model-response', {'step':completed,'finishReason':finish,'chunks':chunks})

    return ThreadingHTTPServer(('127.0.0.1',port),Handler)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=18745)
    parser.add_argument('--output',type=pathlib.Path,required=True)
    args = parser.parse_args()
    server = make_server(args.port,args.output)
    print(json.dumps({'bind':'127.0.0.1','port':server.server_port,'baseUrl':f'http://127.0.0.1:{server.server_port}/v1',
                      'provider':'existing openai / openai-completions','network':'no upstream requests'}),flush=True)
    server.serve_forever()
