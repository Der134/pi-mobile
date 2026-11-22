# -*- coding: utf-8 -*-
"""收口①（代码块）—— 第二轮：先清搜索框、再**确认 focus 落在 composer** 才输入。

FACT（上一轮失败原因）：`input text` 发到**当前聚焦的输入框**；上一轮点了 composer 但焦点仍在搜索框，
于是提示词被送进搜索框（截图可见「没有匹配 …」）。⇒ 本轮加 `focused` 校验。
"""
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

PROMPT = 'Reply with a small dart function inside a fenced code block.'


def editboxes(xml):
    out = []
    for s in re.findall(r'<node[^>]*class="android.widget.EditText"[^>]*>', xml):
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
        if b:
            x1, y1, x2, y2 = (int(v) for v in b.groups())
            out.append((x1, y1, x2, y2, 'focused="true"' in s))
    return sorted(out, key=lambda t: t[1])


def dump_eds(tag):
    xml = pi.dump(tag)
    eds = editboxes(xml)
    for e in eds:
        print('   box y1=%4d (%d,%d,%d,%d) focused=%s' % (e[1], e[0], e[1], e[2], e[3], e[4]))
    return eds, xml


# 1) 清搜索框：优先点「清空」，否则聚焦搜索框全删
xml = pi.dump('pre')
for nd in pi.clickables(xml):
    d = (nd.get('content-desc') or '').strip()
    if '清空' in d:
        pi.tap(nd['cx'], nd['cy'], 1.0)
        print('已点搜索框「清空」')
        break
eds, _ = dump_eds('post_clear')
if not eds:
    print('!! 无 EditText'); sys.exit(1)

# 2) 点 composer（y 最大者）并校验 focus
comp = eds[-1]
cx, cy = (comp[0] + comp[2]) // 2, (comp[1] + comp[3]) // 2
pi.tap(cx, cy, 1.2)
eds2, _ = dump_eds('focus_check')
ok = any(e[4] and abs(e[1] - comp[1]) < 60 for e in eds2)
print('composer 获得焦点:', ok)
if not ok:
    print('!! 焦点未就位，改用 keyevent TAB 切换')
    pi.sh('input', 'keyevent', '61')
    time.sleep(0.8)
    eds2, _ = dump_eds('focus_check2')
    ok = any(e[4] and abs(e[1] - comp[1]) < 60 for e in eds2)
    print('  重试后 composer 焦点:', ok)

# 3) 输入 + 发送
pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
time.sleep(1.0)
eds3, _ = dump_eds('after_type')
pi.sh('input', 'keyevent', '66')
print('已按 Enter 发送；等待回复…')
for i in range(8):
    time.sleep(12)
    pi.shot('cb2_%02d.png' % (i + 1), tag='ui-plan-14-2026-10-09')
print('DONE')
