# -*- coding: utf-8 -*-
"""PA9（A9 过滤验证）：默认「全部工作区」→ 打开开关只看当前工作区 → 关回 → 重启验持久化 → 复原为默认关。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pa9.txt'
RAIL_SESSIONS = (95, 463)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def snapshot(tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    toggle = [b for nd, b in dn(tag + '_t') if '全部工作区' in b or '当前工作区' in b]
    cards = [b[:60] for nd, b in dn(tag + '_c')
             if nd is not None and nd.get('clickable') == 'true' and '·' in b]
    groups = [b[:60] for nd, b in dn(tag + '_g') if b.startswith('工作区 · ')]
    return toggle[:1], cards, groups


def find_switch(tag):
    best = None
    for nd in pi.clickables(pi.dump(tag)):
        if nd['box'][0] > 2600 and nd['box'][1] < 500 and (nd['box'][3] - nd['box'][1]) < 200:
            best = nd
    return best


L = []
L.append('=== PA9 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if 'pipocket' not in pi.focused():
    sys.exit(1)
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

t0, c0, g0 = snapshot('pa9_off')
L.append('① 默认：开关文本 = %s；会话 %d 条；组头 = %s' % (t0, len(c0), g0))
for c in c0:
    L.append('   ' + c)
W.shot('pa9_01_default_off')

sw = find_switch('pa9_sw')
L.append('开关节点 = %r' % ((None if sw is None else list(sw['box'])),))
if sw is not None:
    pi.tap(sw['cx'], sw['cy'], 2.5)
    t1, c1, g1 = snapshot('pa9_on')
    L.append('② 打开后：开关文本 = %s；会话 %d 条；组头 = %s' % (t1, len(c1), g1))
    for c in c1:
        L.append('   ' + c)
    W.shot('pa9_02_only_current')

    # 关回
    sw2 = find_switch('pa9_sw2')
    if sw2 is not None:
        pi.tap(sw2['cx'], sw2['cy'], 2.5)
    t2, c2, g2 = snapshot('pa9_off2')
    L.append('③ 关回后：开关文本 = %s；会话 %d 条；组头 = %s' % (t2, len(c2), g2))

    # 持久化：开 → 重启 → 读
    sw3 = find_switch('pa9_sw3')
    if sw3 is not None:
        pi.tap(sw3['cx'], sw3['cy'], 2.5)
    W.fresh_app()
    time.sleep(2.0)
    t3, c3, g3 = snapshot('pa9_persist')
    L.append('④ 开启后重启 App：开关文本 = %s；会话 %d 条（持久化生效 = %s）' % (
        t3, len(c3), bool(t3 and '当前工作区' in (t3[0] if t3 else ''))))
    W.shot('pa9_03_persisted')
    # 复原为默认关
    sw4 = find_switch('pa9_sw4')
    if sw4 is not None:
        pi.tap(sw4['cx'], sw4['cy'], 2.5)
    t4, c4, _ = snapshot('pa9_final')
    L.append('⑤ 复原：开关文本 = %s；会话 %d 条' % (t4, len(c4)))
    W.shot('pa9_04_restored')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
