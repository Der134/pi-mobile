# -*- coding: utf-8 -*-
"""代码块第 8 轮：先回「聊天」页 → 清空 composer → 输入 ASCII 提示词 → 点发送箭头 → 等 45s。"""
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

PROMPT = 'please show a 5-line dart code example in a fenced code block'


def rail_tap(label, wait=2.0):
    xml = pi.dump('r')
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').strip()
        w, h = nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(nd['cx'], nd['cy'], wait)
            return True
    return False


def eds(tag):
    xml = pi.dump(tag)
    out = []
    for s in re.findall(r'<node[^>]*class="android.widget.EditText"[^>]*>', xml):
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
        if b:
            out.append(tuple(int(v) for v in b.groups()))
    return sorted(out, key=lambda t: t[1])


pi.rotate('landscape')
print('rail 聊天:', rail_tap('聊天'))
time.sleep(1.5)
lst = eds('e0')
print('输入框数:', len(lst), lst[-1] if lst else None)
if not lst:
    print('SKIP 无输入框')
    sys.exit(0)
c = lst[-1]
pi.tap((c[0] + c[2]) // 2, (c[1] + c[3]) // 2, 1.8)
for _ in range(10):
    pi.sh('input', 'keyevent', '67')
pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
time.sleep(1.2)
lst2 = eds('e1')
c2 = lst2[-1] if lst2 else c
pi.tap(2330, (c2[1] + c2[3]) // 2, 1.5)
print('已发送（箭头 y=%d）' % ((c2[1] + c2[3]) // 2))
for i in range(4):
    time.sleep(12)
    pi.shot('cb10_%02d.png' % (i + 1), tag='ui-plan-15-2026-10-09')
print('DONE')
