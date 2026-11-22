# -*- coding: utf-8 -*-
"""PM21：清理分叉/导入探针会话 + 撤 /sdcard 夹具 + 复核设备干净。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm21.txt'
RAIL_SESSIONS = (95, 463)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def cards(tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    return [(nd, b) for nd, b in dn(tag) if nd is not None and nd.get('clickable') == 'true' and '·' in b]


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


L = []
L.append('=== PM21 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

removed = 0
for _ in range(8):
    cs = cards('pm21_c')
    tgt = None
    for nd, b in cs:
        if b.startswith('Part 1 of the A3'):
            tgt = nd
            break
    if tgt is None:
        break
    long_press(tgt['cx'], tgt['cy'])
    done = False
    for nd, b in dn('pm21_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            done = True
            break
    if not done:
        break
    for nd, b in dn('pm21_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break

L.append('删除 A3 探针数 = %d' % removed)
cs2 = cards('pm21_after')
L.append('剩余会话数 = %d' % len(cs2))
for nd, b in cs2[:8]:
    L.append('   ' + b[:70])

pi.sh('rm', '-f', '/sdcard/Download/a3big3.jsonl', '/sdcard/Download/a3small.jsonl')
L.append('sdcard a3 残留 = %d' % pi.sh('ls', '/sdcard/Download/').count('a3'))
L.append('accel=%s user=%s' % (pi.sh('settings', 'get', 'system', 'accelerometer_rotation').strip(),
                               pi.sh('settings', 'get', 'system', 'user_rotation').strip()))
W.shot('pm21_01_clean')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
