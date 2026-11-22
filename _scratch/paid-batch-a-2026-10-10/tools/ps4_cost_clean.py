# -*- coding: utf-8 -*-
"""PS4：读本轮两个 steer/followUp 探针会话的花费 → 删除 → 复核干净。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\ps4.txt'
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
L.append('=== PS4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

cs = cards('ps4_cards')
L.append('会话卡（前 6，含花费）:')
for nd, b in cs[:6]:
    L.append('   ' + b[:110])

# 删除两个探针（标题为 Write a very long 2000 / reply with exactly STEEROK|FOLLOWOK 的会话）
removed = 0
for _ in range(6):
    cs = cards('ps4_del')
    tgt = None
    for nd, b in cs:
        if b.startswith('Write a very long 2000') or b.startswith('reply with exactly STEEROK') or b.startswith('reply with exactly FOLLOWOK'):
            tgt = nd
            break
    if tgt is None:
        break
    long_press(tgt['cx'], tgt['cy'])
    ok = False
    for nd, b in dn('ps4_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            ok = True
            break
    if not ok:
        break
    for nd, b in dn('ps4_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('删除探针会话数 = %d' % removed)
cs2 = cards('ps4_after')
L.append('剩余会话数 = %d' % len(cs2))
for nd, b in cs2[:8]:
    L.append('   ' + b[:90])
W.shot('ps4_01_clean')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
