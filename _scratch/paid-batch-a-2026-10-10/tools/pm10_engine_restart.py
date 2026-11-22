# -*- coding: utf-8 -*-
"""PM10：重启引擎 → 验证 MCP 生效（工具数 / MCP 生态活跃）→ 进入管理页准备删除。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

LOG = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\mcp_server.log'
MANAGE_CARD = (2022, 335)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('(dump %s 失败 %s)' % (tag, e))
        return []


def log_tail(n=6):
    try:
        return io.open(LOG, encoding='utf-8', errors='ignore').read().strip().split('\n')[-n:]
    except Exception:
        return []


tp.log('=== PM10 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

pi.tap(95, 310, 1.8)                       # rail 引擎
ok, _ = W.tap_label('停止引擎', region=(1900, 200, 3200, 2136))
time.sleep(4.0)
ok2, _ = W.tap_label('启动引擎', region=(900, 200, 3200, 2136))
tp.log('重启引擎 = %r' % ((ok, ok2),))
time.sleep(14.0)
W.shot('pm10_01_engine')
tp.log('引擎页相关文本:')
for nd, b in dn('pm10_eng'):
    if any(k in b for k in ('工具', 'MCP', '扩展命令', '活跃')):
        print('   ', list(nd['box']), b[:100])
tp.log('MCP 服务器日志（末 6 行，应出现设备侧再次 tools/list）:')
for l in log_tail():
    print('   ', l[:130])

# 进 MCP 管理页（设置 → MCP 卡片）
pi.tap(95, 772, 1.8)
pi.tap(*MANAGE_CARD, 2.5)
time.sleep(1.0)
rows = [b[:110] for nd, b in dn('pm10_mcp') if b]
tp.log('MCP 管理页文本: %s' % rows[:10])
cli = [(list(nd['box']), b[:60]) for nd, b in dn('pm10_clk')]
tp.log('可点项: %s' % cli[:8])
W.shot('pm10_02_mcp_list')
tp.log('done')
