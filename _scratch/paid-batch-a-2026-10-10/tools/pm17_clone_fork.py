# -*- coding: utf-8 -*-
"""PM17（批次 D 尾项）：用零成本夹具会话验证 **克隆** 与 **分叉** 的结果（每次点击前重新 dump）。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm17.txt'
RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
COMPOSER = (1735, 1970)
PROBE = 'A3SMALL'
DL = '/storage/emulated/0/Download/a3small.jsonl'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def cards(tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    out = []
    for nd, b in dn(tag):
        if nd is not None and nd.get('clickable') == 'true' and '·' in b:
            out.append((nd, b))
    return out


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def menu_op(card, label, tag):
    long_press(card['cx'], card['cy'])
    for nd, b in dn(tag):
        if b == label and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.6)
            return True
    return False


L = []
L.append('=== PM17 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

pi.tap(*RAIL_CHAT, 1.6)
pi.tap(*COMPOSER, 1.2)
pi.sh('input', 'text', '/import%s' % DL.replace('/', '%s') if False else ('/import ' + DL).replace(' ', '%s'))
time.sleep(0.9)
pi.sh('input', 'keyevent', '66')
time.sleep(6.0)
L.append('导入后聊天页提示：%s' % [b[:90] for nd, b in dn('pm17_imp') if '导入' in b][:2])

base = cards('pm17_base')
L.append('导入后会话数 = %d' % len(base))
target = None
for nd, b in base:
    if 'A3' in b or 'a3small' in b or 'Part 1' in b or 'A3FILL' in b:
        target = (nd, b)
        break
if target is None and base:
    target = base[0]
L.append('目标会话 = %r' % ((None if target is None else target[1][:50]),))

# ① 克隆
if target is not None:
    before = len(cards('pm17_b1'))
    ok = menu_op(target[0], '克隆', 'pm17_clone_menu')
    time.sleep(4.5)
    after = cards('pm17_b2')
    L.append('① 克隆：入口=%s 前=%d 后=%d（同名卡 %d）' % (
        ok, before, len(after), sum(1 for _, b in after if target[1][:18] in b)))
    W.shot('pm17_01_clone')

# ② 分叉
cards_now = cards('pm17_f0')
tg = None
for nd, b in cards_now:
    if target is not None and target[1][:18] in b:
        tg = (nd, b)
        break
if tg is not None:
    before2 = len(cards_now)
    ok2 = menu_op(tg[0], '分叉', 'pm17_fork_menu')
    time.sleep(3.0)
    panel = [b[:70] for nd, b in dn('pm17_fork_panel') if b]
    L.append('② 分叉面板：%s' % panel[:5])
    W.shot('pm17_02_fork_panel')
    # 选第一个分叉点（面板里含用户消息文本的可点项）
    pick = None
    for nd, b in dn('pm17_fork_clk'):
        if nd is not None and nd['box'][1] > 1500 and len(b) > 6 and 'Scrim' not in b and '取消' not in b:
            pick = (nd, b)
            break
    L.append('② 选点 = %r' % ((None if pick is None else (list(pick[0]['box']), pick[1][:40])),))
    if pick is not None:
        pi.tap(pick[0]['cx'], pick[0]['cy'], 4.5)
        after2 = cards('pm17_f2')
        L.append('② 分叉后会话数 = %d（前 %d）；前 3: %s' % (
            len(after2), before2, [b[:34] for _, b in after2[:3]]))
        pi.tap(*RAIL_CHAT, 2.0)
        chat = [b[:90] for nd, b in dn('pm17_chat') if '分叉' in b or '已' in b]
        L.append('② 聊天页回执：%s' % chat[:3])
        W.shot('pm17_03_forked')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
