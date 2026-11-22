# -*- coding: utf-8 -*-
"""PB9：官方包回归 —— 设置→Shell 的 npmCommand 行应重新有值；引擎运行中；会话与旋转复核。"""
import io
import subprocess
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pb9.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


L = []
L.append('=== PB9 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# 设置 → Shell（滚到 Shell 组；nav 行「Shell」）
pi.tap(95, 772, 1.8)
for nd, b in dn('pb9_nav'):
    if b.strip() == 'Shell' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.8)
        break
time.sleep(1.2)
rows = [b[:120] for nd, b in dn('pb9_shell') if 'npmCommand' in b or 'shellPath' in b]
L.append('Shell 组相关行：%s' % rows[:3])
W.shot('pb9_01_shell')

pi.tap(95, 310, 1.8)
L.append('引擎状态 = %s' % [b[:30] for nd, b in dn('pb9_eng') if '运行中' in b or '已停止' in b][:1])
pi.tap(95, 463, 1.6)
cards = [b[:46] for nd, b in dn('pb9_cards') if nd is not None and nd.get('clickable') == 'true' and '·' in b]
L.append('会话 %d 条：%s' % (len(cards), cards[:6]))
pi.rotate('landscape')
pi.restore_rotation()
L.append('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                               pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
