# -*- coding: utf-8 -*-
"""收口①（代码块）第三轮：直接把**一段含 ``` 的文本**打进 composer 并发送（不依赖模型）。

若用户消息走 MarkdownView（`chat_page.dart:1829` 的分支），则应在气泡里渲染成 PiCodeBlock。
"""
import re
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

CODE = '```dart\nvoid main() { print("hi"); }\n```'


def eds(tag):
    xml = pi.dump(tag)
    out = []
    for s in re.findall(r'<node[^>]*class="android.widget.EditText"[^>]*>', xml):
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', s)
        if b:
            x1, y1, x2, y2 = (int(v) for v in b.groups())
            out.append((x1, y1, x2, y2, 'focused="true"' in s))
    return sorted(out, key=lambda t: t[1]), xml


pi.rotate('landscape')
shot = pi.shot('cb3_state.png', tag='ui-plan-14-2026-10-09')
print('起始截图已存；可见 EditText：')
lst, _ = eds('start')
for e in lst:
    print('   y1=%4d (%d,%d,%d,%d) focused=%s' % (e[1], e[0], e[1], e[2], e[3], e[4]))

if not lst:
    print('!! 当前无输入框（可能不在聊天页）')
    sys.exit(1)

comp = lst[-1]
for attempt in (1, 2):
    pi.tap((comp[0] + comp[2]) // 2, (comp[1] + comp[3]) // 2, 1.5)
    lst2, _ = eds('focus%d' % attempt)
    foc = [e for e in lst2 if e[4]]
    print('attempt %d: 聚焦框 y1=%s（composer y1=%d）' % (attempt, [e[1] for e in foc], comp[1]))
    if any(abs(e[1] - comp[1]) < 60 for e in foc):
        break

pi.sh('input', 'text', CODE.replace(' ', '%s').replace('\n', '%s'))
time.sleep(1.0)
lst3, _ = eds('typed')
print('输入后各框 focused：', [(e[1], e[4]) for e in lst3])
pi.shot('cb3_typed.png', tag='ui-plan-14-2026-10-09')
pi.sh('input', 'keyevent', '66')
print('已 Enter；等待渲染…')
time.sleep(8)
pi.shot('cb3_sent.png', tag='ui-plan-14-2026-10-09')
print('DONE')
