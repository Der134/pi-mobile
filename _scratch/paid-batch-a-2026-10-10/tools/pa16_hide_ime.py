# -*- coding: utf-8 -*-
"""PA16：安全收键盘（仅当 dumpsys 确认 IME 显示时发一次 BACK，并断言前台仍是 pipocket）→ 点空态动作 → 复核。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa16.txt'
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


def tog(tag):
    for nd, b in dn(tag):
        if b.startswith('全部工作区') or b.startswith('当前工作区'):
            return b[:26]
    return '?'


def act(tag):
    for nd, b in dn(tag):
        if '显示全部工作区' in b and nd is not None:
            return nd
    return None


def ime_shown():
    out = pi.sh('dumpsys', 'input_method')
    return out.count('mInputShown=true')


def focused():
    out = pi.sh('dumpsys', 'window', 'displays')
    for line in out.split('\n'):
        if 'mCurrentFocus' in line:
            return line.strip()
    return '?'


L = []
L.append('=== PA16 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

# 构造：过滤 ON + 查询无命中
t = tog('pa16_0') if False else '?'
pi.tap(*RAIL_SESSIONS, 1.6)
t = tog('pa16_1')
L.append('起始 toggle=%s' % t)
if not t.startswith('当前工作区'):
    pi.tap(*SWITCH, 2.5)
    L.append('打开过滤 → %s' % tog('pa16_2'))
pi.tap(*RAIL_SESSIONS, 1.6)
pi.tap(*SEARCH_FIELD, 1.0)
pi.sh('input', 'text', NOMATCH)
time.sleep(2.0)
L.append('空态：toggle=%s；空态=%s' % (
    tog('pa16_3'), [b[:70] for _, b in dn('pa16_3') if '没有匹配' in b][:1]))

L.append('IME shown 计数（前）= %d' % ime_shown())
L.append('发 BACK 前前台 = %s' % focused())
if ime_shown() > 0:
    pi.sh('input', 'keyevent', '4')
    time.sleep(1.5)
    L.append('IME shown 计数（后）= %d' % ime_shown())
    L.append('BACK 后前台 = %s' % focused())
else:
    L.append('（IME 未显示 ⇒ 不发 BACK）')
W.shot('pa16_01_after_hide_ime')

a = act('pa16_4')
L.append('动作节点 = %r' % ((None if a is None else list(a['box'])),))
if a is not None:
    pi.tap(a['cx'], a['cy'], 2.5)
    time.sleep(1.5)
    L.append('点动作后 toggle=%s' % tog('pa16_5'))
    W.shot('pa16_02_after_action')

# 收尾：清空搜索 + 过滤关 + 卡片
pi.tap(*RAIL_SESSIONS, 1.6)
for nd, b in dn('pa16_clr'):
    if b == '清空' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.4)
        break
time.sleep(1.2)
if tog('pa16_6').startswith('当前工作区'):
    pi.tap(*SWITCH, 2.5)
    L.append('（收尾）关掉过滤')
pi.tap(*RAIL_SESSIONS, 1.6)
cards = [b[:44] for nd, b in dn('pa16_7') if nd is not None and nd.get('clickable') == 'true' and '·' in b]
L.append('最终：toggle=%s；卡片 %d；组头=%s' % (
    tog('pa16_8'), len(cards),
    [b[:50] for _, b in dn('pa16_8') if b.startswith('工作区 · ')]))
for c in cards:
    L.append('   ' + c)
W.shot('pa16_03_final')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
