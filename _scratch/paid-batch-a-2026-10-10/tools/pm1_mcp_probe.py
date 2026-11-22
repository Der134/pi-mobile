# -*- coding: utf-8 -*-
"""PM1：探测 App「MCP 生态」页结构（添加 Server 流程的节点/字段/按钮）。"""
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


tp.log('=== PM1 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
W.fresh_app()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

pi.tap(95, 772, 1.8)                     # rail 设置
hit = None
for nd, b in dn('pm1_nav'):
    if 'MCP' in b:
        hit = (nd, b)
        break
desc = None if hit is None else (list(hit[0]['box']), hit[1][:40])
tp.log('设置页 MCP 入口 = %r' % (desc,))
if hit is not None:
    pi.tap(hit[0]['cx'], hit[0]['cy'], 2.0)
    W.shot('pm1_01_mcp')
    nodes = dn('pm1_page')
    tp.log('页面文本（前 12）:')
    for nd, b in nodes[:12]:
        if b:
            print('   ', list(nd['box']), b[:90])
    tp.log('可点项:')
    for nd in pi.clickables(pi.dump('pm1_clk')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        print('   ', list(nd['box']), b[:70])
tp.log('done')
