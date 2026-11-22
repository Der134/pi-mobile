# -*- coding: utf-8 -*-
"""PB5：流式**中途真中止**（点 composer 右端圆钮 = 停止键；dump 失败时容错）。"""
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
COMPOSER = (1735, 1970)
STOP = (2300, 1940)          # composer 右端圆钮（流式中为「停止」，发送态为箭头）
LONG = ('Write a very long 2000-word essay about the history of the Roman Empire. '
        'Output only the essay.')


def flat(tag):
    try:
        return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('  (dump %s 失败：%s)' % (tag, e))
        return []


tp.log('=== PB5 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != LAND:
    pi.rotate('landscape')
pi.tap(95, 310, 1.8)
ok, box = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
if ok:
    tp.log('引擎已启动 %s' % (box,))
    time.sleep(10.0)

pi.tap(95, 616, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', LONG.replace(' ', '%s'))
time.sleep(0.8)
pi.sh('input', 'keyevent', '66')
time.sleep(1.6)
W.shot('pb5_01_streaming')
tp.log('发送后 1.6s 截图完毕 —— 现在点停止键 %s' % (STOP,))
pi.tap(*STOP, 1.0)
time.sleep(6.0)
W.shot('pb5_02_after')
ts = flat('pb5_after')
tp.log('中止后相关文本：')
for x in ts:
    if any(k in x for k in ('中止', '停止', '取消', 'abort', 'Aborted', '已停止', '失败')):
        tp.log('   %s' % x[:130])
tp.log('done')
