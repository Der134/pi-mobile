import io
import json

DL = '/storage/emulated/0/Download'
DEF = '/storage/emulated/0/pi agent/default'


def session(sid, cwd, user_text):
    rows = [
        {'type': 'session', 'id': sid, 'timestamp': '2026-10-10T06:20:00.000Z', 'cwd': cwd, 'version': '1.0.4'},
        {'type': 'message', 'id': 'u1', 'timestamp': '2026-10-10T06:20:01.000Z',
         'message': {'role': 'user', 'content': user_text}},
        {'type': 'message', 'id': 'a1', 'parentId': 'u1', 'timestamp': '2026-10-10T06:20:02.000Z',
         'message': {'role': 'assistant', 'content': [{'type': 'text', 'text': 'ok'}]}},
    ]
    return '\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n'


base = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10'
io.open(base + r'\dlonly.jsonl', 'w', encoding='utf-8', newline='\n').write(
    session('dlonly-probe', DL, 'DLONLY probe question'))
io.open(base + r'\defonly.jsonl', 'w', encoding='utf-8', newline='\n').write(
    session('defonly-probe', DEF, 'DEFONLY probe question'))
print('wrote dlonly.jsonl / defonly.jsonl')
