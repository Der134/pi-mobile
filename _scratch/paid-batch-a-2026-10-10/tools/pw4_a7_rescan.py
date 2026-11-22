# -*- coding: utf-8 -*-
"""PW4：A7 全补 —— 真机复扫（无标签可点节点数应从 7 → 0；`hint` 计入标签）。"""
import io
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pw4.txt'
RAIL = {'引擎': (95, 310), '会话': (95, 463), '聊天': (95, 616), '设置': (95, 772)}

L = []
L.append('=== PW4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')
L.append('版本 = %s' % pi.sh('dumpsys', 'package', 'com.pipocket.pipoc').split('versionName=')[1].split('\n')[0].strip())

tot_c = tot_un = 0
for name, (x, y) in RAIL.items():
    pi.tap(x, y, 1.8)
    time.sleep(0.7)
    xml = pi.dump('pw4_' + name)
    nodes = re.findall(r'<node[^>]*>', xml)
    click = un = 0
    det = []
    for t in nodes:
        a = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', t))
        if a.get('clickable') != 'true':
            continue
        click += 1
        # 标签口径：text / content-desc / hint 任一非空即视为「可朗读」
        if not (a.get('text') or a.get('content-desc') or a.get('hint')):
            un += 1
            det.append((a.get('class', '').split('.')[-1], a.get('bounds', '')))
    tot_c += click
    tot_un += un
    L.append('%s：可点 %d；**无标签 %d** %s' % (name, click, un, det[:4]))
L.append('合计：可点 %d，无标签 %d（%.1f%%）' % (tot_c, tot_un, 100.0 * tot_un / max(1, tot_c)))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1500])
