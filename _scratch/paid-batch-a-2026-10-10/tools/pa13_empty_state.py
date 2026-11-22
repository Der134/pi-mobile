# -*- coding: utf-8 -*-
"""PA13（v1.2.21 验证续）：过滤∧搜索的空态新文案 + 一键「显示全部工作区」；随后清理探针。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa13.txt'
RAIL_SESSIONS = (95, 463)
SEARCH_FIELD = (1550, 307)
SWITCH = (3058, 307)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def state(tag):
    pi.tap(*RAIL_SESSIONS, 1.6)
    tog = [b for nd, b in dn(tag + '_t') if b.startswith('全部工作区') or b.startswith('当前工作区')]
    cards = [b[:46] for nd, b in dn(tag + '_c')
             if nd is not None and nd.get('clickable') == 'true' and '·' in b]
    empty = [b[:100] for nd, b in dn(tag + '_e') if '没有' in b or '暂无' in b or '还没有' in b]
    act = [nd for nd, b in dn(tag + '_a') if '显示全部工作区' in b and nd is not None]
    return (tog[0] if tog else '?'), cards, empty, act


L = []
L.append('=== PA13 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

t0, c0, e0, _ = state('pa13_a')
L.append('起始：%s；卡片 %d' % (t0, len(c0)))
if not t0.startswith('当前工作区'):
    pi.tap(*RAIL_SESSIONS, 1.6)
    pi.tap(*SWITCH, 2.5)
    t0, c0, e0, _ = state('pa13_a2')
    L.append('已打开过滤：%s；卡片 %d' % (t0, len(c0)))

# 搜 DLONLY（只在另一个工作区存在）
pi.tap(*RAIL_SESSIONS, 1.6)
pi.tap(*SEARCH_FIELD, 1.0)
pi.sh('input', 'text', 'DLONLY')
time.sleep(2.0)
t1, c1, e1, a1 = state('pa13_b')
L.append('① 过滤 + 搜 DLONLY：开关=%s；卡片 %d；空态=%s；动作节点=%s' % (
    t1, len(c1), e1[:1], [list(x['box']) for x in a1][:1]))
W.shot('pa13_01_empty')

if a1:
    pi.tap(a1[0]['cx'], a1[0]['cy'], 2.5)
    t2, c2, e2, a2 = state('pa13_c')
    L.append('② 点「显示全部工作区」后：开关=%s；卡片 %d；含 DLONLY 的卡 %d' % (
        t2, len(c2), sum(1 for x in c2 if 'DLONLY' in x)))
    for c in c2:
        L.append('   ' + c)
    W.shot('pa13_02_after')
else:
    L.append('!! 没找到「显示全部工作区」动作')

# 清空搜索
pi.tap(*RAIL_SESSIONS, 1.6)
for nd, b in dn('pa13_d'):
    if b == '清空' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.6)
        break
t3, c3, e3, _ = state('pa13_e')
L.append('③ 清空搜索后：%s；卡片 %d' % (t3, len(c3)))

# 清理两个探针会话
removed = 0
for _ in range(6):
    pi.tap(*RAIL_SESSIONS, 1.6)
    tgt = None
    for nd, b in dn('pa13_del'):
        if nd is not None and nd.get('clickable') == 'true' and ('DLONLY' in b or 'DEFONLY' in b):
            tgt = nd
            break
    if tgt is None:
        break
    pi.sh('input', 'swipe', tgt['cx'], tgt['cy'], tgt['cx'], tgt['cy'], 900)
    time.sleep(1.6)
    ok = False
    for nd, b in dn('pa13_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            ok = True
            break
    if not ok:
        break
    for nd, b in dn('pa13_cf'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('删除探针 = %d' % removed)
t4, c4, e4, _ = state('pa13_f')
L.append('最终：%s；卡片 %d；组头 = %s' % (
    t4, len(c4), [b[:52] for nd, b in dn('pa13_g') if b.startswith('工作区 · ')]))
for c in c4:
    L.append('   ' + c)
W.shot('pa13_03_final')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
