# -*- coding: utf-8 -*-
"""PA10：在会话列表里读 A3 探针会话的**完整卡片文本**（含费用）→ 删除。**全程不用 BACK**。"""
import re
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
KEY = 'Part 1 of the A3'


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def a3_cards():
    pi.tap(*RAIL_SESSIONS, 1.8)
    out = []
    for nd in pi.nodes(pi.dump('pa10')):
        b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if KEY in b:
            out.append((nd['box'], b))
    return out


tp.log('=== PA10 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

cards = a3_cards()
tp.log('A3 卡片 %d 张：' % len(cards))
for b, s in cards:
    m = re.search(r'(\d+ 条.*)$', s)
    tp.log('  %s | 尾部: %r' % (b, (m.group(1) if m else s[-60:])[:90]))
W.shot('pa10_00_cards')

# 删除（按卡片 box 直接长按；每删一张重新取列表）
for i in range(len(cards)):
    cs = a3_cards()
    if not cs:
        tp.log('第 %d 张：已无 A3 卡片' % i)
        break
    box = cs[0][0]
    long_press((box[0] + box[2]) // 2, (box[1] + box[3]) // 2)
    ok, _ = W.tap_label('删除会话', region=(600, 200, 3200, 2200))
    time.sleep(1.3)
    ok2, _ = W.tap_label('删除', region=(600, 200, 3200, 2200))
    tp.log('删第 %d 张 -> menu=%s confirm=%s' % (i, ok, ok2))
    time.sleep(0.8)
W.shot('pa10_01_after')
tp.log('残留 A3 卡片 = %d' % len(a3_cards()))
tp.log('done')
