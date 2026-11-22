# -*- coding: utf-8 -*-
"""收口①（代码块）第四轮：走「让模型回一段代码块」的正路 —— 键盘弹出后 composer 会上移到 y≈805，
用 dump 找到**聚焦中的** EditText，输入 ASCII 提示词，然后点 composer 右端的**发送箭头**（不用 Enter）。"""
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

PROMPT = 'please reply with a small dart function inside a fenced code block'


def focused_edit(tag):
    xml = pi.dump(tag)
    for s in re.findall(r'<node[^>]*class="android.widget.EditText"[^>]*>', xml):
        if 'focused="true"' not in s:
            continue
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
        if b:
            x1, y1, x2, y2 = (int(v) for v in b.groups())
            return (x1, y1, x2, y2)
    return None


pi.rotate('landscape')
# 1) 点 composer（未弹键盘时它在底部 y≈1894）
xml = pi.dump('pre')
cands = []
for s in re.findall(r'<node[^>]*class="android.widget.EditText"[^>]*>', xml):
    b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
    if b:
        cands.append(tuple(int(v) for v in b.groups()))
cands.sort(key=lambda t: t[1])
if not cands:
    print('!! 无输入框'); sys.exit(1)
comp = cands[-1]
print('点 composer', comp)
pi.tap((comp[0] + comp[2]) // 2, (comp[1] + comp[3]) // 2, 2.0)

# 2) 键盘弹出后，聚焦框应上移
fe = focused_edit('focus')
print('聚焦框:', fe)
if not fe:
    print('!! 无聚焦输入框'); sys.exit(1)

# 3) 输入提示词
pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
time.sleep(1.0)

# 4) 点 composer 右端的发送箭头（聚焦框右端内缩 40px）
sx, sy = fe[2] - 45, (fe[1] + fe[3]) // 2
print('点发送箭头', (sx, sy))
pi.tap(sx, sy, 1.5)
for i in range(6):
    time.sleep(12)
    pi.shot('cb4_%02d.png' % (i + 1), tag='ui-plan-14-2026-10-09')
    print('  +%ds' % ((i + 1) * 12))
print('DONE')
