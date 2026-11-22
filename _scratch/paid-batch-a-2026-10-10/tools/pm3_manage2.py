# -*- coding: utf-8 -*-
"""PM3：精确点 MCP 卡片的「管理 →」（按 dump 节点坐标），再探测管理面板。"""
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


tp.log('=== PM3 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if not require_app():
    sys.exit(1)

hit = None
for nd, b in dn('pm3_before'):
    if '管理' in b and nd['box'][0] > 900:
        hit = (nd, b)
        break
tp.log('找到「管理」节点 = %r' % ((None if hit is None else (list(hit[0]['box']), hit[1][:40])),))
if hit is not None:
    pi.tap(hit[0]['cx'], hit[0]['cy'], 2.5)
    W.shot('pm3_01_after_manage')
    tp.log('点后文本:')
    for nd, b in dn('pm3_after')[:16]:
        if b:
            print('   ', list(nd['box']), b[:110])
    tp.log('点后可点项:')
    for nd in pi.clickables(pi.dump('pm3_clk')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        print('   ', list(nd['box']), b[:80])
tp.log('done')
