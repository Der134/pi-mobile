# -*- coding: utf-8 -*-
"""PM12：验证 MCP 生效（引擎页计数 + 服务器侧重连日志），全部输出走文件（避免控制台 GBK 崩）。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

LOG = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\mcp_server.log'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm12.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


lines = []
lines.append('=== PM12 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
time.sleep(1.0)
if pi.shot_size() != (3200, 2136):
    pi.rotate('landscape')

for nd, b in dn('pm12_eng'):
    if any(k in b for k in ('工具', 'MCP', '扩展命令', '活跃', '运行中', '已停止', '自检')):
        lines.append('  %s %s' % (list(nd['box']) if nd else '-', b[:120]))
W.shot('pm12_01_engine')

try:
    tail = io.open(LOG, encoding='utf-8', errors='ignore').read().strip().split('\n')[-14:]
except Exception as e:
    tail = ['(读日志失败 %s)' % e]
lines.append('--- MCP 服务器日志（末 14 行）---')
lines.extend('  ' + t[:150] for t in tail)

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
print('WROTE', OUT)
