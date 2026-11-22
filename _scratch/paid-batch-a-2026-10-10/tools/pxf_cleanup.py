# -*- coding: utf-8 -*-
"""PXF：删掉 A8 测试留下的空会话（工作区 = 已删的 imported 目录），并复核设备终态。"""
import io
import sys
import time

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

import pi  # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxf.txt'
RAIL_SESSIONS = (95, 463)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception:
        return []


def cards(tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    return [(nd, b) for nd, b in dn(tag)
            if nd is not None and nd.get('clickable') == 'true' and '·' in b and '条' in b]


L = []
L.append('=== PXF %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

removed = 0
for _ in range(6):
    tgt = None
    for nd, b in cards('pxf_c'):
        if '0 条' in b and ('imported' in b or '无文本消息' in b):
            tgt = nd
            break
    if tgt is None:
        break
    pi.sh('input', 'swipe', tgt['cx'], tgt['cy'], tgt['cx'], tgt['cy'], 900)
    time.sleep(1.6)
    ok = False
    for nd, b in dn('pxf_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            ok = True
            break
    if not ok:
        break
    for nd, b in dn('pxf_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('删除测试空会话 = %d' % removed)
cs = cards('pxf_after')
L.append('剩余会话 %d 条：' % len(cs))
for nd, b in cs[:8]:
    L.append('   ' + b[:64])

pi.tap(95, 310, 1.8)
L.append('引擎 = %s' % ([b[:40] for nd, b in dn('pxf_eng') if '运行中' in b or '已停止' in b][:1],))
pi.rotate('landscape')
pi.restore_rotation()
L.append('accel=%s' % pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip())
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:1400])
