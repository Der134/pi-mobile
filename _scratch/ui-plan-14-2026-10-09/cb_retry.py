# -*- coding: utf-8 -*-
"""代码块重试（第 7 轮）：清空 composer → 打 ASCII 提示词 → 点发送箭头 (2330,996) → 等 45s。"""
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

PROMPT = ('please show a 5-line dart code example in a fenced code block')


def eds(tag):
    xml = pi.dump(tag)
    out = []
    for s in re.findall(r'<node[^>]*class="android.widget.EditText"[^>]*>', xml):
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
        if b:
            out.append(tuple(int(v) for v in b.groups()))
    return sorted(out, key=lambda t: t[1])


pi.rotate('landscape')
ime = pi.sh('settings', 'get', 'secure', 'default_input_method').strip()
print('IME =', ime)
lst = eds('e0')
if not lst:
    print('!! 无输入框'); sys.exit(1)
c = lst[-1]
print('composer =', c)
pi.tap((c[0] + c[2]) // 2, (c[1] + c[3]) // 2, 1.8)
lst2 = eds('e1')
if lst2:
    c = lst2[-1]
for _ in range(8):                      # 清空
    pi.sh('input', 'keyevent', '67')
pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
time.sleep(1.2)
lst3 = eds('e2')
print('输入后 composer =', lst3[-1] if lst3 else '?')
arrow_y = (lst3[-1][1] + lst3[-1][3]) // 2 if lst3 else 996
pi.tap(2330, arrow_y, 1.5)
print('已点发送箭头 (2330,%d)' % arrow_y)
for i in range(4):
    time.sleep(12)
    pi.shot('cb9_%02d.png' % (i + 1), tag='ui-plan-14-2026-10-09')
print('DONE')
