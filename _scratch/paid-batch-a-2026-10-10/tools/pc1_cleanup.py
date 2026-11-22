# -*- coding: utf-8 -*-
"""PC1：设备还原（删本轮探针会话 + 清 /sdcard 夹具 + 恢复自动旋转）。"""
import re
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def delete_by(pred, tag):
    """pred(desc) -> bool；删一张返回 True。"""
    pi.tap(*RAIL_SESSIONS, 1.8)
    hits = []
    for nd in pi.clickables(pi.dump('pc1_%s' % tag)):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if pred(d):
            hits.append(nd)
    if not hits:
        return False
    nd = hits[0]
    long_press(nd['cx'], nd['cy'])
    ok, _ = W.tap_label('删除会话', region=(600, 200, 3200, 2200))
    if not ok:
        return False
    time.sleep(1.3)
    ok2, _ = W.tap_label('删除', region=(600, 200, 3200, 2200))
    time.sleep(1.5)
    return ok2


tp.log('=== PC1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

targets = [
    ('B429PROBE', 'b429'),
    ('Write a very long 2000', 'essay1'),
    ('Write a very long 2000', 'essay2'),
    ('（附件：图片 pa3pic', 'attach'),
    ('（无文本消息）', 'blank'),
]
for key, tag in targets:
    n = 0
    while n < 3 and delete_by(lambda d, k=key: k in d, '%s%d' % (tag, n)):
        n += 1
    tp.log('删除 %r -> %d 张' % (key, n))
W.shot('pc1_after_delete')

# 残留检查
pi.tap(*RAIL_SESSIONS, 1.8)
rest = []
for nd in pi.nodes(pi.dump('pc1_final')):
    b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
    if any(k in b for k in ('B429PROBE', 'Write a very long 2000', 'pa3pic')):
        rest.append(b[:60])
tp.log('残留探针 = %d %s' % (len(rest), rest[:3]))

pi.sh('rm', '-f', '/sdcard/Download/pa3pic.png')
tp.log('sdcard pa3pic 残留 = %d' % pi.sh('ls', '/sdcard/Download/').count('pa3pic'))
pi.rotate('landscape')
pi.restore_rotation()
tp.log('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                             pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
tp.log('done')
