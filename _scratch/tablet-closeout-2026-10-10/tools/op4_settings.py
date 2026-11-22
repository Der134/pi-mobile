# -*- coding: utf-8 -*-
"""OP4：设置面功能回归 —— ① compact 诊断开关（B15）开→关（还原）；② MCP 协议生态页 + 管理 hub。"""
import time

import tp
import pi
import w2_walkthrough as W


def find_switch(xml, row_label):
    """在含该标签的行右侧找可点开关节点（竖屏 x>1400 / 横屏 x>2400 的点击节点，y 同行）。"""
    row = None
    for nd in pi.nodes(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if row_label in b:
            row = nd
            break
    if row is None:
        return None
    y1, y2 = row['box'][1], row['box'][3]
    best = None
    for nd in pi.clickables(xml):
        if nd['box'][1] <= y2 and nd['box'][3] >= y1 and nd['cx'] > 1500:
            if best is None or nd['box'][0] > best['box'][0]:
                best = nd
    return best


def row_text(xml, row_label):
    for nd in pi.nodes(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if row_label in b and b.strip():
            return b.strip()[:110]
    return ''


tp.log('=== OP4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
pi.rotate('landscape')
W.fresh_app()
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('压缩与重试', region=(100, 200, 1000, 2300), maxarea=900 * 220)
W.shot('op4_00_compact_settings')
xml = pi.dump('op4_compact')
tp.log('row: %s' % row_text(xml, 'compact'))
sw = find_switch(xml, 'compact')
tp.log('诊断开关节点 -> %s' % (None if sw is None else sw['box']))
if sw:
    for i in (1, 2):
        pi.tap(sw['cx'], sw['cy'], 2.2)
        img, p = tp.shot('op4_%02d_diag_toggle%d' % (i, i))
        x2 = pi.dump('op4_after%d' % i)
        tp.log('  toggle %d -> row: %s' % (i, row_text(x2, 'compact')))
        sw2 = find_switch(x2, 'compact')
        if sw2:
            sw = sw2

# MCP 协议生态组 + hub
W.tap_label('MCP 协议生态', region=(100, 200, 1000, 2300), maxarea=900 * 220)
W.shot('op4_10_mcp_group')
ok, box = W.tap_label('管理', region=(900, 200, 3200, 2200))
tp.log('MCP 管理 -> %s %s' % (ok, box))
if ok:
    time.sleep(2.0)
    W.shot('op4_11_mcp_hub')
    for nd in pi.nodes(pi.dump('op4_hub')):
        b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ')
        if b.strip() and len(b.strip()) > 3:
            tp.log('   hub: %s' % b.strip()[:110])
tp.log('done')
