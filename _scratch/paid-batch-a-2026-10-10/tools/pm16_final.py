# -*- coding: utf-8 -*-
"""PM16：退回首层 → 重启引擎（清掉已删除的 MCP 引用）→ 复核计数与状态。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm16.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def tap_text(needle, tag):
    for nd, b in dn(tag):
        if needle in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            return b[:30]
    return None


L = []
L.append('=== PM16 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
L.append('退回首层 -> %r' % (tap_text('Back', 'pm16_back'),))
time.sleep(1.2)
pi.tap(95, 310, 1.8)
time.sleep(1.0)
L.append('停止引擎 -> %r' % (tap_text('停止引擎', 'pm16_s1'),))
time.sleep(5.0)
L.append('启动引擎 -> %r' % (tap_text('启动引擎', 'pm16_s2'),))
time.sleep(15.0)
W.shot('pm16_01_engine')
L.append('引擎页计数：')
for nd, b in dn('pm16_eng'):
    if any(k in b for k in ('工具', 'MCP', '扩展命令', '活跃', '运行中')):
        L.append('  ' + b[:150])
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
