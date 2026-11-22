# -*- coding: utf-8 -*-
"""OP7：列出「压缩与重试」卡里的全部开关（box + checked），把「自动压缩」还原为 ON，并确认诊断开关为 OFF。"""
import time

import tp
import pi
import w2_walkthrough as W


def switches(xml):
    out = []
    for nd in pi.clickables(xml):
        x1, y1, x2, y2 = nd['box']
        if x1 > 1700 and (y2 - y1) < 200 and (x2 - x1) < 200:
            out.append(nd)
    return sorted(out, key=lambda n: n['box'][1])


def label_of(xml, y):
    """取该 y 附近最靠左的短文本作为行名。"""
    best = None
    for nd in pi.nodes(xml):
        x1, y1, x2, y2 = nd['box']
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if not b or y1 > y + 40 or y2 < y - 40 or x1 > 1700:
            continue
        if best is None or (y1 + y2) / 2 - y < 0:
            best = b
    return (best or '')[:48]


tp.log('=== OP7 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
W.tap_label('设置', maxarea=400 * 400)
W.tap_label('压缩与重试', region=(100, 200, 1000, 2300), maxarea=900 * 220)
xml = pi.dump('op7_list')
sws = switches(xml)
tp.log('开关清单（%d 个）：' % len(sws))
for i, nd in enumerate(sws):
    tp.log('  [%d] %s checked=%s  row=%r' % (i, nd['box'], nd.get('checked'),
                                             label_of(xml, (nd['box'][1] + nd['box'][3]) // 2)))

# 自动压缩 = 清单里 y 最小的开关
if sws:
    first = sws[0]
    if first.get('checked') == 'false':
        pi.tap(first['cx'], first['cy'], 2.2)
        x2 = pi.dump('op7_fix')
        s2 = switches(x2)[0]
        tp.log('自动压缩已还原 -> checked=%s box=%s' % (s2.get('checked'), s2['box']))
    else:
        tp.log('自动压缩本来就是 ON -> %s' % first['box'])
    W.shot('op7_00_switches')

# MCP 组卡（管理入口）
W.tap_label('MCP 协议生态', region=(100, 200, 1000, 2300), maxarea=900 * 220)
xml = pi.dump('op7_mcp')
card = None
for nd in pi.clickables(xml):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ')
    if 'MCP 服务器' in b or '暴露模式' in b:
        card = nd
        break
tp.log('MCP 组卡 -> %s' % (None if card is None else card['box']))
if card:
    pi.tap(card['cx'], card['cy'], 2.5)
    W.shot('op7_10_mcp_hub')
    for nd in pi.nodes(pi.dump('op7_hub')):
        b = ((nd.get('content-desc') or '') + ' ' + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        if len(b) > 4:
            tp.log('   hub: %s' % b[:100])
tp.log('done')
