# -*- coding: utf-8 -*-
"""PM19：用多消息夹具（a3session，51 条）验证**分叉**是否真的另存为新会话。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm19.txt'
RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)
DL = '/storage/emulated/0/Download/a3big3.jsonl'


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
L.append('=== PM19 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

pi.tap(*RAIL_CHAT, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', ('/import ' + DL).replace(' ', '%s'))
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(7.0)
L.append('导入回执：%s' % [b[:80] for nd, b in dn('pm19_imp') if '导入' in b][:1])

cs = cards('pm19_base')
L.append('导入后会话数 = %d' % len(cs))
tgt = None
for nd, b in cs:
    if 'A3FILL' in b or 'Part 1' in b or 'A3' in b:
        tgt = (nd, b)
        break
if tgt is None and cs:
    tgt = cs[0]
L.append('目标 = %r' % ((None if tgt is None else tgt[1][:50]),))

if tgt is not None:
    tgtnd = tgt[0]
    long_press(tgtnd['cx'], tgtnd['cy'])
    opened = False
    for nd, b in dn('pm19_menu'):
        if b == '分叉' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            opened = True
            break
    L.append('分叉菜单 -> %s' % opened)
    time.sleep(3.0)
    panel = [(list(nd['box']), b[:50]) for nd, b in dn('pm19_panel') if b]
    L.append('面板 = %s' % panel[:8])
    W.shot('pm19_01_panel')
    n_before = len(cards('pm19_b'))
    # 选**第一个**（最早）分叉点
    pick = None
    for nd, b in dn('pm19_clk'):
        if nd is not None and nd['box'][1] > 1200 and len(b) > 6 and 'Scrim' not in b and '取消' not in b:
            pick = (nd, b)
            break
    L.append('选点 = %r' % ((None if pick is None else (list(pick[0]['box']), pick[1][:40])),))
    if pick is not None:
        pi.tap(pick[0]['cx'], pick[0]['cy'], 5.0)
    time.sleep(2.0)
    n_after = len(cards('pm19_a'))
    L.append('分叉前 %d → 后 %d' % (n_before, n_after))
    pi.tap(*RAIL_CHAT, 2.0)
    chat = [b[:100] for nd, b in dn('pm19_chat') if '分叉' in b or '失败' in b or '已' in b]
    L.append('聊天页文本：%s' % chat[:4])
    W.shot('pm19_02_after_fork')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
