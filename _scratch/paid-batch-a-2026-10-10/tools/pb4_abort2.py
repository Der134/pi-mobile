# -*- coding: utf-8 -*-
"""PB4（批次 B）：流式**中途真中止**取证（先启动引擎，再在流式中点停止键）。"""
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
COMPOSER = (1735, 1970)
LONG = ('Write a very long 2000-word essay about the history of the Roman Empire. '
        'Output only the essay.')


def flat(tag):
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def trailing_button():
    """composer 右端圆钮（发送/停止同位置，流式中为停止）。"""
    best = None
    for nd in pi.clickables(pi.dump('pb4_btn')):
        x1, y1, x2, y2 = nd['box']
        if x1 > 2100 and 1840 < y1 < 2030 and (x2 - x1) < 200:
            best = nd
            break
    return best


tp.log('=== PB4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != LAND:
    pi.rotate('landscape')

# 引擎可能已被上一轮误停 ⇒ 启动
pi.tap(95, 310, 1.8)
ok, box = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
tp.log('启动引擎 -> %s %s' % (ok, box))
time.sleep(10.0)
W.shot('pb4_00_engine')

pi.tap(95, 616, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', LONG.replace(' ', '%s'))
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')

t0 = time.time()
tapped = None
while time.time() - t0 < 25:
    time.sleep(0.7)
    b = trailing_button()
    if b is not None:
        pi.tap(b['cx'], b['cy'], 0.3)
        tapped = b['box']
        break
tp.log('流式中点「停止」= %r（t=%.1fs）' % (tapped, time.time() - t0))
W.shot('pb4_01_right_after_stop')
time.sleep(5.0)
ts = flat('pb4_after')
tp.log('中止后相关文本：')
for x in ts:
    if any(k in x for k in ('中止', '停止', '取消', 'abort', 'Aborted', '已停止')):
        tp.log('   %s' % x[:130])
W.shot('pb4_02_after')
tp.log('done')
