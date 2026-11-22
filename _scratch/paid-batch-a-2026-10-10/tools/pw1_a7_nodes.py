# -*- coding: utf-8 -*-
"""PW1：A7 全补前置 —— 列出 4 个页面里「可点但无 text/content-desc」节点的 class/hint/bounds，确定补标签的位置。"""
import io
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402
import tp  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pw1.txt'
RAIL = {'引擎': (95, 310), '会话': (95, 463), '聊天': (95, 616), '设置': (95, 772)}

L = []
L.append('=== PW1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

for name, (x, y) in RAIL.items():
    pi.tap(x, y, 1.8)
    time.sleep(0.7)
    xml = pi.dump('pw1_' + name)
    nodes = re.findall(r'<node[^>]*>', xml)
    un = []
    for t in nodes:
        a = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', t))
        if a.get('clickable') == 'true' and not a.get('text') and not a.get('content-desc'):
            un.append((a.get('class', '').split('.')[-1], a.get('hint', ''), a.get('resource-id', ''), a.get('bounds', '')))
    L.append('%s：无标签可点 %d 个' % (name, len(un)))
    for c, hint, rid, b in un:
        L.append('   class=%-22s hint=%-30r id=%-14s %s' % (c, hint, rid, b))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2600])
