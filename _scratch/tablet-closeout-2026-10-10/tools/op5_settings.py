# -*- coding: utf-8 -*-
"""OP5：设置面功能回归（修正）—— ① compact 诊断开关（B15）开→还原；② MCP 协议生态组 + 管理 hub。"""
import time

import tp
import pi
import w2_walkthrough as W


def smallest_with(xml, label):
    best = None
    for nd in pi.nodes(xml):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
        if label in b:
            a = (nd['box'][2] - nd['box'][0]) * (nd['box'][3] - nd['box'][1])
            if best is None or a < best[0]:
                best = (a, nd)
    return None if best is None else best[1]


def switch_right_of(xml, row):
    y1, y2 = row['box'][1], row['box'][3]
    best = None
    for nd in pi.clickables(xml):
        if nd['box'][1] <= y2 and nd['box'][3] >= y1 and nd['cx'] > 1500:
            if best is None or nd['box'][0] > best['box'][0]:
                best = nd
    return best


tp.log('=== OP5 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('压缩与重试', region=(100, 200, 1000, 2300), maxarea=900 * 220)
W.shot('op5_00_compact')

for i in (1, 2, 3):
    xml = pi.dump('op5_compact%d' % i)
    row = smallest_with(xml, 'compact 诊断帧')
    if row is None:
        tp.log('轮%d: 未定位「compact 诊断帧」行' % i)
        break
    sw = switch_right_of(xml, row)
    tp.log('轮%d row=%s switch=%s checked=%s' % (
        i, row['box'], None if sw is None else sw['box'],
        None if sw is None else sw.get('checked')))
    if sw is None:
        break
    pi.tap(sw['cx'], sw['cy'], 2.4)
    img, p = tp.shot('op5_%02d_toggle%d' % (i, i))
    x2 = pi.dump('op5_after%d' % i)
    row2 = smallest_with(x2, 'compact 诊断帧')
    sw2 = switch_right_of(x2, row2) if row2 else None
    tp.log('   拨后 checked=%s shot=%s' % (
        None if sw2 is None else sw2.get('checked'), p))

W.tap_label('MCP 协议生态', region=(100, 200, 1000, 2300), maxarea=900 * 220)
W.shot('op5_10_mcp_group')
ok, box = W.tap_label('管理', region=(900, 200, 3200, 2200))
tp.log('MCP 管理 -> %s %s' % (ok, box))
if ok:
    time.sleep(2.0)
    W.shot('op5_11_mcp_hub')
    for nd in pi.nodes(pi.dump('op5_hub')):
        b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if len(b) > 4:
            tp.log('   hub: %s' % b[:110])
tp.log('done')
