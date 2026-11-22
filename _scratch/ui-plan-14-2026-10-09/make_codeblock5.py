# -*- coding: utf-8 -*-
"""收口①（代码块）第五轮：切 ASCII 输入法 → composer 输入提示词 → 点发送箭头 → 等回复 → 截图。"""
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

PROMPT = 'reply with a small dart function inside a fenced code block'


def focused_edit(tag):
    xml = pi.dump(tag)
    for s in re.findall(r'<node[^>]*class="android.widget.EditText"[^>]*>', xml):
        if 'focused="true"' not in s:
            continue
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
        if b:
            return tuple(int(v) for v in b.groups()), s
    return None, xml


pi.sh('ime', 'set', 'com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME')
time.sleep(2.0)
print('IME =', pi.sh('settings', 'get', 'secure', 'default_input_method').strip())

pi.rotate('landscape')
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
pi.tap((comp[0] + comp[2]) // 2, (comp[1] + comp[3]) // 2, 2.0)

fe, _ = focused_edit('focus')
print('聚焦框:', fe)
if not fe:
    print('!! 无聚焦框'); sys.exit(1)

pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
time.sleep(1.2)
fe2, node = focused_edit('typed')
txt = re.search(r'text="([^"]*)"', node) if node else None
print('输入后聚焦框:', fe2, '| 框内 text =', (txt.group(1)[:60] if txt else '?'))
pi.shot('cb5_typed.png', tag='ui-plan-14-2026-10-09')

if fe2:
    pi.tap(fe2[2] - 45, (fe2[1] + fe2[3]) // 2, 1.5)
    print('已点发送箭头')
for i in range(6):
    time.sleep(12)
    pi.shot('cb5_%02d.png' % (i + 1), tag='ui-plan-14-2026-10-09')
    print('  +%ds' % ((i + 1) * 12))
print('DONE')
