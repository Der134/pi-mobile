# -*- coding: utf-8 -*-
"""PM4：点 MCP 卡片（整卡 clickable，box 900,179–3145,491）→ 探测管理面板/列表/添加入口。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)


def require_app():
    for _ in range(6):
        if 'pipocket' in pi.focused():
            return True
        time.sleep(0.8)
        pi.awake_foreground()
    return False


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('(dump %s 失败 %s)' % (tag, e))
        return []


tp.log('=== PM4 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if not require_app():
    sys.exit(1)

card = None
for nd, b in dn('pm4_before'):
    if 'MCP 服务器' in b and nd.get('clickable') == 'true':
        card = nd
        break
tp.log('MCP 卡片节点 = %r' % ((None if card is None else (list(card['box']), b[:40])),))
if card is None:
    # 退回：按已知 box 中心点
    pi.tap(2022, 335, 2.5)
else:
    pi.tap(card['cx'], min(card['cy'], 400), 2.5)
W.shot('pm4_01_after')
time.sleep(0.5)
tp.log('点后文本（前 14）:')
for nd, b in dn('pm4_after')[:14]:
    if b:
        print('   ', list(nd['box']), b[:110])
tp.log('点后可点项:')
for nd in pi.clickables(pi.dump('pm4_clk')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    print('   ', list(nd['box']), b[:80])
tp.log('done')
