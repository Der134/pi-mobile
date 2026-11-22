# -*- coding: utf-8 -*-
"""PM11：退回主层 → 真正重启引擎 → 验证 MCP 生效（工具数 / MCP 生态 / 服务器侧重连）。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

LOG = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\mcp_server.log'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('(dump %s 失败 %s)' % (tag, e))
        return []


def tap_text(needle, tag):
    for nd, b in dn(tag):
        if needle in b:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            return (list(nd['box']), b[:30])
    return None


def log_tail(n=8):
    try:
        return io.open(LOG, encoding='utf-8', errors='ignore').read().strip().split('\n')[-n:]
    except Exception:
        return []


tp.log('=== PM11 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
# 退回首层（MCP 管理页是推入页；Back 按钮在左上）
if tap_text('Back', 'pm11_back') is None:
    tp.log('(未找到 Back，按坐标点)')
    pi.tap(70, 152, 1.5)
time.sleep(1.5)
tp.log('退回首层后标题 = %s' % [b[:40] for nd, b in dn('pm11_root') if b][:4])

pi.tap(95, 310, 1.8)
time.sleep(1.0)
tp.log('引擎页按钮文本 = %s' % [b[:24] for nd, b in dn('pm11_eng') if '引擎' in b][:4])
r1 = tap_text('停止引擎', 'pm11_stop')
tp.log('停止引擎 -> %r' % (r1,))
time.sleep(5.0)
r2 = tap_text('启动引擎', 'pm11_start')
tp.log('启动引擎 -> %r' % (r2,))
time.sleep(16.0)
W.shot('pm11_01_after_restart')
tp.log('引擎页相关文本:')
for nd, b in dn('pm11_after'):
    if any(k in b for k in ('工具', 'MCP', '扩展命令', '活跃', '运行中')):
        print('   ', list(nd['box']), b[:110])
tp.log('MCP 服务器日志（末 8 行；设备重启引擎应重新 initialize + tools/list）:')
for l in log_tail():
    print('   ', l[:130])
tp.log('done')
