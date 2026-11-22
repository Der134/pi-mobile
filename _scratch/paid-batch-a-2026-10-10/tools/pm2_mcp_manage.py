# -*- coding: utf-8 -*-
"""PM2：进入 MCP「管理」→ 探测服务器列表与「添加」入口。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
MANAGE = (1760, 187)          # MCP 卡片右侧「管理 →」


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


tp.log('=== PM2 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
if not require_app():
    sys.exit(1)
if pi.shot_size() != LAND:
    pi.rotate('landscape')

pi.tap(*MANAGE, 2.5)
W.shot('pm2_01_manage')
tp.log('管理页文本:')
for nd, b in dn('pm2_page')[:14]:
    if b:
        print('   ', list(nd['box']), b[:110])
tp.log('可点项:')
for nd in pi.clickables(pi.dump('pm2_clk')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    print('   ', list(nd['box']), b[:80])
tp.log('done')
