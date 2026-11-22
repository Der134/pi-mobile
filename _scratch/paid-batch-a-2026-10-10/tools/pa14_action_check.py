# -*- coding: utf-8 -*-
"""PA14：单点复核「显示全部工作区」动作（每次点击前重新 dump）+ 收尾清理（过滤回关、删探针）。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa14.txt'
RAIL_SESSIONS = (95, 463)
SEARCH_FIELD = (1550, 307)
SWITCH = (3058, 307)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def report(tag):
    """返回 (toggle 文本列表, 卡片, 空态, 动作节点列表)。"""
    pi.tap(*RAIL_SESSIONS, 1.6)
    togs = [(list(nd['box']), b[:30]) for nd, b in dn(tag + '_t')
            if b.startswith('全部工作区') or b.startswith('当前工作区')]
    cards = [b[:44] for nd, b in dn(tag + '_c')
             if nd is not None and nd.get('clickable') == 'true' and '·' in b]
    empty = [b[:100] for nd, b in dn(tag + '_e') if '没有' in b or '暂无' in b or '还没有' in b]
    acts = [(nd, b) for nd, b in dn(tag + '_a') if '显示全部工作区' in b and nd is not None]
    return togs, cards, empty, acts


L = []
L.append('=== PA14 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

togs, cards, empty, acts = report('pa14_0')
L.append('起始 toggle=%s；卡片 %d；空态=%s' % (togs[:2], len(cards), empty[:1]))

# 先清掉搜索，再确保过滤 ON
pi.tap(*RAIL_SESSIONS, 1.6)
for nd, b in dn('pa14_clr'):
    if b == '清空' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.4)
        break
time.sleep(1.0)
togs, cards, empty, acts = report('pa14_1')
if not any('当前工作区' in t for _, t in togs):
    pi.tap(*SWITCH, 2.5)
    togs, cards, empty, acts = report('pa14_2')
L.append('过滤开：toggle=%s；卡片 %d' % (togs[:2], len(cards)))

# 搜 DLONLY → 空态
pi.tap(*RAIL_SESSIONS, 1.6)
pi.tap(*SEARCH_FIELD, 1.0)
pi.sh('input', 'text', 'DLONLY')
time.sleep(2.0)
togs, cards, empty, acts = report('pa14_3')
L.append('空态：toggle=%s；卡片 %d；空态=%s；动作=%s' % (
    togs[:2], len(cards), empty[:1], [list(n['box']) for n, _ in acts][:1]))
W.shot('pa14_01_empty')

# **重新 dump 后**点动作
if acts:
    tgt = acts[0][0]
    L.append('点动作 @%s' % (list(tgt['box']),))
    pi.tap(tgt['cx'], tgt['cy'], 2.5)
    time.sleep(1.5)
    togs2, cards2, empty2, acts2 = report('pa14_4')
    L.append('点后：toggle=%s；卡片 %d；含 DLONLY 的卡 %d；动作=%s' % (
        togs2[:2], len(cards2), sum(1 for c in cards2 if 'DLONLY' in c),
        [list(n['box']) for n, _ in acts2][:1]))
    W.shot('pa14_02_after_action')

# 收尾：确保过滤 OFF + 清搜索 + 删探针
pi.tap(*RAIL_SESSIONS, 1.6)
togs3, _, _, _ = report('pa14_5')
if any('当前工作区' in t for _, t in togs3):
    pi.tap(*SWITCH, 2.5)
    L.append('（收尾）关掉过滤')
pi.tap(*RAIL_SESSIONS, 1.6)
for nd, b in dn('pa14_clr2'):
    if b == '清空' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.4)
        break
time.sleep(1.2)

removed = 0
for _ in range(6):
    pi.tap(*RAIL_SESSIONS, 1.6)
    tgt = None
    for nd, b in dn('pa14_del'):
        if nd is not None and nd.get('clickable') == 'true' and ('DLONLY' in b or 'DEFONLY' in b):
            tgt = nd
            break
    if tgt is None:
        break
    pi.sh('input', 'swipe', tgt['cx'], tgt['cy'], tgt['cx'], tgt['cy'], 900)
    time.sleep(1.6)
    ok = False
    for nd, b in dn('pa14_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            ok = True
            break
    if not ok:
        break
    for nd, b in dn('pa14_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('删除探针 = %d' % removed)

togs4, cards4, empty4, _ = report('pa14_6')
L.append('最终：toggle=%s；卡片 %d；组头=%s' % (
    togs4[:2], len(cards4),
    [b[:50] for nd, b in dn('pa14_g') if b.startswith('工作区 · ')]))
for c in cards4:
    L.append('   ' + c)
W.shot('pa14_03_final')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
