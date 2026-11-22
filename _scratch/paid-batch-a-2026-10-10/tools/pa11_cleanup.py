# -*- coding: utf-8 -*-
"""PA11：清理 A9 验证残留（Download 里的空会话）+ 复核工作区/旋转。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa11.txt'
RAIL_SESSIONS = (95, 463)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


L = []
L.append('=== PA11 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

removed = 0
for _ in range(4):
    pi.tap(*RAIL_SESSIONS, 1.8)
    tgt = None
    for nd, b in dn('pa11_c'):
        if nd is not None and nd.get('clickable') == 'true' and b.startswith('（无文本消息）'):
            tgt = nd
            break
    if tgt is None:
        break
    pi.sh('input', 'swipe', tgt['cx'], tgt['cy'], tgt['cx'], tgt['cy'], 900)
    time.sleep(1.6)
    ok = False
    for nd, b in dn('pa11_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            ok = True
            break
    if not ok:
        break
    for nd, b in dn('pa11_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('删除空会话 = %d' % removed)

pi.tap(*RAIL_SESSIONS, 1.8)
cards = [b[:56] for nd, b in dn('pa11_left') if nd is not None and nd.get('clickable') == 'true' and '·' in b]
togg = [b for nd, b in dn('pa11_t') if b.startswith('全部工作区') or b.startswith('当前工作区')]
L.append('剩余会话 %d 条；开关 = %s' % (len(cards), togg[:1]))
for c in cards:
    L.append('   ' + c)
L.append('会话组头 = %s' % [b[:60] for nd, b in dn('pa11_g') if b.startswith('工作区 · ')])

# 引擎页工作区
pi.tap(95, 310, 1.8)
L.append('引擎页工作区 = %s' % [b[:80] for nd, b in dn('pa11_eng') if '工作区' in b][:2])
pi.rotate('landscape')
pi.restore_rotation()
L.append('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                               pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
W.shot('pa11_01_clean')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
