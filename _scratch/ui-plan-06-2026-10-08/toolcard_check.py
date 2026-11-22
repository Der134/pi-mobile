# -*- coding: utf-8 -*-
"""打开一个含工具调用的会话，展开工具卡，检查展开态输出块在**蓝底 codeBg** 下的可读性。"""
import os
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi      # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-06-2026-10-08'
TAG = '06-flat/r2fix'


def rail_tap(label, wait=1.6):
    xml = pi.dump('rail_tc')
    for n in pi.clickables(xml):
        d = (n.get('content-desc') or '').strip()
        w, h = n['box'][2] - n['box'][0], n['box'][3] - n['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(n['cx'], n['cy'], wait)
            return True
    print('!! rail', label)
    return False


pi.awake_foreground()
pi.rotate('landscape')
rail_tap('聊天')
img = pi.shot('tc_01_chat.png', tag=TAG)
print('chat', img.size)

# 会话栏里的会话卡（点第一张）
xml = pi.dump('tc_sessions')
cands = [n for n in pi.clickables(xml)
         if 30 <= n['cx'] <= 700 and 200 <= n['cy'] <= 2000 and (n['box'][2] - n['box'][0]) > 300]
print('会话卡候选:', len(cands))
for n in cands[:6]:
    print('  ', n['box'], (n.get('content-desc') or '')[:60])
if cands:
    pi.tap(cands[0]['cx'], cands[0]['cy'], 3.0)
    img = pi.shot('tc_02_opened.png', tag=TAG)
    print('opened', img.size, 'nonwhite=%.4f' % pi.nonwhite(img))
