# -*- coding: utf-8 -*-
"""生成 2× 上下文夹具（线性消息链）：把 a3session.jsonl 的 message 段重复两轮，parentId 串成一条链。"""
import io
import json

SRC = r'F:\workspace\pi-mobile\_scratch\a3-stall-2026-10-10\a3session.jsonl'
DST = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\a3session2x.jsonl'

lines = [l for l in io.open(SRC, encoding='utf-8') if l.strip()]
header = json.loads(lines[0])
msgs = [json.loads(l) for l in lines[1:]]
header['id'] = 'a3session2x-probe'
header['timestamp'] = '2026-10-10T04:30:00.000Z'

out = [header]
prev = None
for r in (1, 2):
    for i, m in enumerate(msgs):
        n = dict(m)
        n['id'] = 'x%d_%s' % (r, m['id'])
        if prev:
            n['parentId'] = prev
        else:
            n.pop('parentId', None)
        out.append(n)
        prev = n['id']

with io.open(DST, 'w', encoding='utf-8', newline='\n') as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
size = sum(len(json.dumps(o, ensure_ascii=False).encode('utf-8')) + 1 for o in out)
print('wrote %s : %d 条 / %d B（≈ %.1fk tokens 粗估）' % (DST, len(out), size, size / 3.9 / 1000))
