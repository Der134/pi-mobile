# -*- coding: utf-8 -*-
"""PA9：读两个 A3 导入会话的精确费用（统计面板）→ 删除探针会话。"""
import time

import tp
import pi
import w2_walkthrough as W

RAIL_SESSIONS = (95, 463)
RAIL_CHAT = (95, 616)
KEY = 'Part 1 of the A3'


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


def dump_flat(tag):
    return [((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
            for nd in pi.nodes(pi.dump(tag))]


def open_session_named(i):
    pi.tap(*RAIL_SESSIONS, 1.8)
    hits = []
    for nd in pi.clickables(pi.dump('pa9_s%d' % i)):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if KEY in d:
            hits.append(nd)
    if i >= len(hits):
        return None
    nd = hits[i]
    pi.tap(nd['cx'], nd['cy'], 2.6)
    return ((nd.get('content-desc') or '')[:80])


def cost_of(tag):
    """从聊天页读到：头部金额 chip + 统计条 + 点开费用面板后的值。"""
    pi.tap(*RAIL_CHAT, 1.8)
    vals = []
    for x in dump_flat('pa9_%s' % tag):
        if x.startswith('$') or '费用' in x or 'tok' in x or '缓存' in x:
            vals.append(x[:120])
    # 点金额 chip 打开面板
    xml = pi.dump('pa9_chip_%s' % tag)
    for nd in pi.clickables(xml):
        d = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if d.strip().startswith('$') and nd['box'][1] < 330:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            break
    time.sleep(1.0)
    panel = [x for x in dump_flat('pa9_panel_%s' % tag) if '费用' in x or x.strip().startswith('$')]
    W.shot('pa9_%s_panel' % tag)
    pi.sh('input', 'keyevent', '4')      # 关面板（这里不是页面返回，仅关闭 sheet）
    time.sleep(0.8)
    return vals, panel


tp.log('=== PA9 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

for i, tag in ((0, 'a3big'), (1, 'a3big2')):
    nm = open_session_named(i)
    tp.log('--- %s: 打开 %r' % (tag, nm))
    v, p = cost_of(tag)
    for x in v:
        tp.log('   chat: %s' % x)
    for x in p:
        tp.log('   panel: %s' % x)

# 删除这两个探针会话
for i in range(2):
    pi.tap(*RAIL_SESSIONS, 1.8)
    tgt = None
    for nd in pi.clickables(pi.dump('pa9_del%d' % i)):
        d = (nd.get('content-desc') or '').replace('&#10;', ' ')
        if KEY in d:
            tgt = nd
            break
    if tgt is None:
        tp.log('删 A3 探针 %d -> not-found' % i)
        continue
    long_press(tgt['cx'], tgt['cy'])
    ok, _ = W.tap_label('删除会话', region=(600, 200, 3200, 2200))
    time.sleep(1.3)
    ok2, _ = W.tap_label('删除', region=(600, 200, 3200, 2200))
    tp.log('删 A3 探针 %d -> menu=%s confirm=%s' % (i, ok, ok2))
W.shot('pa9_after_delete')
rest = [x for x in dump_flat('pa9_final') if KEY in x]
tp.log('残留 A3 探针 = %d' % len(rest))
tp.log('done')
