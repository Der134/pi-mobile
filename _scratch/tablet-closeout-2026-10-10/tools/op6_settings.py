# -*- coding: utf-8 -*-
"""OP6：修正 —— ① 还原「自动压缩」为 ON；② 精确定位「compact 诊断帧」行做 B15 开→还原；③ MCP 组页可点项清单。"""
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


def switch_at(xml, row):
    """与该行垂直重叠、且在右侧（x>1500）的可点开关。"""
    y1, y2 = row['box'][1], row['box'][3]
    best = None
    for nd in pi.clickables(xml):
        if nd['box'][1] <= y2 + 6 and nd['box'][3] >= y1 - 6 and nd['cx'] > 1500:
            if best is None or abs((nd['box'][1] + nd['box'][3]) / 2 - (y1 + y2) / 2) < \
                    abs((best['box'][1] + best['box'][3]) / 2 - (y1 + y2) / 2):
                best = nd
    return best


tp.log('=== OP6 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('压缩与重试', region=(100, 200, 1000, 2300), maxarea=900 * 220)

# ① 还原自动压缩
xml = pi.dump('op6_a')
row = smallest_with(xml, 'compaction.enabled')
sw = switch_at(xml, row) if row else None
tp.log('自动压缩 row=%s switch=%s checked=%s' % (row['box'] if row else None,
                                                 sw['box'] if sw else None,
                                                 sw.get('checked') if sw else None))
if sw is not None and sw.get('checked') == 'false':
    pi.tap(sw['cx'], sw['cy'], 2.2)
    x2 = pi.dump('op6_a2')
    sw2 = switch_at(x2, smallest_with(x2, 'compaction.enabled'))
    tp.log('   已还原 -> checked=%s' % (sw2.get('checked') if sw2 else None))
W.shot('op6_00_restored')

# ② 诊断开关（B15）
for i in (1, 2):
    xml = pi.dump('op6_d%d' % i)
    row = smallest_with(xml, 'diagCompactFrames')
    sw = switch_at(xml, row) if row else None
    tp.log('轮%d 诊断 row=%s switch=%s checked=%s' % (
        i, row['box'] if row else None, sw['box'] if sw else None,
        sw.get('checked') if sw else None))
    if sw is None:
        break
    pi.tap(sw['cx'], sw['cy'], 2.4)
    x2 = pi.dump('op6_d%d_after' % i)
    row2 = smallest_with(x2, 'diagCompactFrames')
    sw2 = switch_at(x2, row2) if row2 else None
    tp.log('   拨后 checked=%s' % (sw2.get('checked') if sw2 else None))
    W.shot('op6_%02d_diag%d' % (i, i))

# ③ MCP 组页可点项 + 管理入口
W.tap_label('MCP 协议生态', region=(100, 200, 1000, 2300), maxarea=900 * 220)
W.shot('op6_10_mcp_group')
for nd in pi.clickables(pi.dump('op6_mcp')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    if b:
        tp.log('   mcp-click: %s %s' % (nd['box'], b[:80]))
tp.log('done')
