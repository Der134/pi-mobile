# -*- coding: utf-8 -*-
"""收口①（代码块）：在会话里产出一条**带 ``` 代码块**的助手消息，供真机目视语法配色。

流程：rail 聊天 → 点输入框 → input text → Enter（composer 的 textInputAction=send）→ 等回复 → 截图。
"""
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

PROMPT = 'Please reply with a tiny dart function inside a fenced code block, nothing else.'


def rail_tap(label, wait=2.0):
    xml = pi.dump('x_rail')
    for nd in pi.clickables(xml):
        d = (nd.get('content-desc') or '').strip()
        w, h = nd['box'][2] - nd['box'][0], nd['box'][3] - nd['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(nd['cx'], nd['cy'], wait)
            return True
    return False


print('rail 聊天:', rail_tap('聊天'))
time.sleep(1.5)
xml = pi.dump('composer')
eds = re.findall(r'<node[^>]*class="android.widget.EditText"[^>]*>', xml)
print('EditText 数:', len(eds))
if eds:
    b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', eds[0])
    x1, y1, x2, y2 = (int(v) for v in b.groups())
    print('输入框 bounds', (x1, y1, x2, y2))
    pi.tap((x1 + x2) // 2, (y1 + y2) // 2, 1.2)
    pi.sh('input', 'text', PROMPT.replace(' ', '%s'))
    time.sleep(0.8)
    pi.sh('input', 'keyevent', '66')          # Enter = 发送（TextInputAction.send）
    print('已发送，等待模型回复…')
    for i in range(9):
        time.sleep(10)
        img = pi.shot('codeblock_wait.png', tag='ui-plan-14-2026-10-09')
        print('  %ds 已截图' % ((i + 1) * 10))
    print('DONE')
else:
    print('!! 未找到输入框，dump 片段：')
    print(xml[:1200])
