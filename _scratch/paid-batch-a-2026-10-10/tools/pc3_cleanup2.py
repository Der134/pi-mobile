# -*- coding: utf-8 -*-
"""PC3：删除 3 个 `reply` 失败探针会话 + 恢复自动旋转 + 终态复核。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pc3.txt'
RAIL_SESSIONS = (95, 463)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def cards(tag):
    pi.tap(*RAIL_SESSIONS, 1.6)
    return [(nd, b) for nd, b in dn(tag)
            if nd is not None and nd.get('clickable') == 'true' and '·' in b]


L = []
L.append('=== PC3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

removed = 0
for _ in range(8):
    tgt = None
    for nd, b in cards('pc3_c'):
        if b.startswith('reply'):
            tgt = nd
            break
    if tgt is None:
        break
    pi.sh('input', 'swipe', tgt['cx'], tgt['cy'], tgt['cx'], tgt['cy'], 900)
    time.sleep(1.6)
    ok = False
    for nd, b in dn('pc3_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            ok = True
            break
    if not ok:
        break
    for nd, b in dn('pc3_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('删除 reply 探针 = %d' % removed)

cs = cards('pc3_after')
L.append('剩余会话 %d 条：' % len(cs))
for nd, b in cs[:8]:
    L.append('   ' + b[:70])

pi.rotate('landscape')
pi.restore_rotation()
L.append('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                               pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
L.append('前台 = %s' % pi.focused())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
