# -*- coding: utf-8 -*-
"""PM20：分叉 —— 在面板里按「Part 3」前缀精确选点（上一次误取到版本标签）。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm20.txt'
RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)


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
L.append('=== PM20 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

cs = cards('pm20_base')
L.append('会话数 = %d；前 3: %s' % (len(cs), [b[:36] for _, b in cs[:3]]))
tgt = None
for nd, b in cs:
    if 'Part 1 of the A3' in b:
        tgt = (nd, b)
        break
L.append('目标 = %r' % ((None if tgt is None else tgt[1][:40]),))
if tgt is not None:
    long_press(tgt[0]['cx'], tgt[0]['cy'])
    for nd, b in dn('pm20_menu'):
        if b == '分叉' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            break
    time.sleep(3.0)
    pick = None
    for nd, b in dn('pm20_panel'):
        if nd is not None and b.startswith('Part 3'):
            pick = (nd, b)
            break
    L.append('选中分叉点 = %r' % ((None if pick is None else (list(pick[0]['box']), pick[1][:40])),))
    W.shot('pm20_01_panel')
    if pick is not None:
        pi.tap(pick[0]['cx'], pick[0]['cy'], 6.0)
    time.sleep(2.5)
    cs2 = cards('pm20_after')
    L.append('分叉后会话数 = %d；前 3: %s' % (len(cs2), [b[:36] for _, b in cs2[:3]]))
    pi.tap(*RAIL_CHAT, 2.0)
    chat = [b[:110] for nd, b in dn('pm20_chat') if '分叉' in b or '失败' in b or '已切' in b or '已分' in b]
    L.append('聊天页文本 = %s' % chat[:4])
    W.shot('pm20_02_after')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
