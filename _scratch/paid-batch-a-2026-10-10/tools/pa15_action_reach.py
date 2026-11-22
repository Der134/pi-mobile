# -*- coding: utf-8 -*-
"""PA15：空态动作可达性 —— 先用 ESC 收起软键盘，再点「显示全部工作区」并复核。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa15.txt'
RAIL_SESSIONS = (95, 463)
SEARCH_FIELD = (1550, 307)
SWITCH = (3058, 307)
NOMATCH = 'ZZZNOMATCH'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def toggles(tag):
    return [(list(nd['box']), b[:26]) for nd, b in dn(tag) if b.startswith('全部工作区') or b.startswith('当前工作区')]


def acts(tag):
    return [(nd, b) for nd, b in dn(tag) if '显示全部工作区' in b and nd is not None]


def cards(tag):
    pi.tap(*RAIL_SESSIONS, 1.6)
    return [b[:44] for nd, b in dn(tag) if nd is not None and nd.get('clickable') == 'true' and '·' in b]


L = []
L.append('=== PA15 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

t = toggles('pa15_0')
L.append('起始 toggle=%s' % (t[:1],))
if not any('当前工作区' in x for _, x in t):
    pi.tap(*SWITCH, 2.5)
    L.append('已打开过滤 → toggle=%s' % (toggles('pa15_1')[:1],))

pi.tap(*RAIL_SESSIONS, 1.6)
pi.tap(*SEARCH_FIELD, 1.0)
pi.sh('input', 'text', NOMATCH)
time.sleep(2.0)
L.append('空态 toggle=%s；动作=%s；空态文本=%s' % (
    toggles('pa15_2')[:1], [list(n['box']) for n, _ in acts('pa15_2')][:1],
    [b[:70] for _, b in dn('pa15_2') if '没有匹配' in b][:1]))
W.shot('pa15_01_empty_with_ime')

# 收键盘（ESC；避免 BACK —— BACK 在无键盘时会退页/退App）
pi.sh('input', 'keyevent', '111')
time.sleep(1.5)
a2 = acts('pa15_3')
L.append('ESC 后 动作=%s' % ([list(n['box']) for n, _ in a2][:1],))
W.shot('pa15_02_after_esc')
if a2:
    tgt = a2[0][0]
    pi.tap(tgt['cx'], tgt['cy'], 2.5)
    time.sleep(1.5)
    L.append('点动作后 toggle=%s' % (toggles('pa15_4')[:1],))
    W.shot('pa15_03_after_action')
else:
    L.append('!! ESC 后仍找不到动作节点')

# 收尾：清空搜索 + 确保过滤关 + 卡片数
pi.tap(*RAIL_SESSIONS, 1.6)
for nd, b in dn('pa15_clr'):
    if b == '清空' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.4)
        break
time.sleep(1.2)
t5 = toggles('pa15_5')
if any('当前工作区' in x for _, x in t5):
    pi.tap(*SWITCH, 2.5)
    L.append('（收尾）关掉过滤')
c5 = cards('pa15_6')
L.append('最终：toggle=%s；卡片 %d；组头=%s' % (
    toggles('pa15_7')[:1], len(c5),
    [b[:50] for _, b in dn('pa15_7') if b.startswith('工作区 · ')]))
for c in c5:
    L.append('   ' + c)
W.shot('pa15_04_final')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
