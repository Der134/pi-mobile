# -*- coding: utf-8 -*-
"""PM14：删除 probe-http 条目 → 复核列表清空 + 引擎卡计数还原（不重启；配置面还原即可）。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm14.txt'
MANAGE_CARD = (2022, 335)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def snap(tag):
    return [b for nd, b in dn(tag) if b]


L = []
L.append('=== PM14 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

# 当前应在「暴露策略」面板；先关掉（点 Scrim 上部空白，不用 BACK）
for nd, b in dn('pm14_a'):
    if b == 'Dismiss' and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 1.5)
        break
time.sleep(1.0)

# 找「删除」并点
hit = None
for nd, b in dn('pm14_b'):
    if b == '删除' and nd is not None:
        hit = nd
        break
L.append('删除按钮 = %r' % ((None if hit is None else list(hit['box'])),))
if hit is not None:
    pi.tap(hit['cx'], hit['cy'], 2.0)
    time.sleep(1.2)
    L.append('--- 点删除后（可能弹确认） ---')
    L.extend('  ' + b[:120] for b in snap('pm14_c')[:12])
    W.shot('pm14_01_confirm')
    # 确认（如有）
    for nd, b in dn('pm14_d'):
        if b in ('删除', '确定', '确认删除') and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            L.append('已点确认：%s' % b)
            break
    time.sleep(1.5)
    L.append('--- 删除后管理页 ---')
    L.extend('  ' + b[:140] for b in snap('pm14_e')[:12])
    W.shot('pm14_02_deleted')

# 引擎页计数复核
pi.tap(70, 152, 1.5)              # Back 退回首层（应用内 Back 按钮，非系统键）
pi.tap(95, 310, 1.8)
time.sleep(1.5)
L.append('--- 引擎页计数 ---')
for nd, b in dn('pm14_f'):
    if any(k in b for k in ('工具', 'MCP', '扩展命令', '活跃')):
        L.append('  %s' % b[:140])
W.shot('pm14_03_engine')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
