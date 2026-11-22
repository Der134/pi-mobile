# -*- coding: utf-8 -*-
"""PM13：读 MCP 管理页「诊断信息（CLI 原文）」→ 删除 probe-http 条目（还原用户 mcp.json）→ 复核。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm13.txt'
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
L.append('=== PM13 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

# 进管理页
pi.tap(95, 772, 1.8)
pi.tap(*MANAGE_CARD, 2.5)
time.sleep(1.2)
L.append('--- 管理页（进） ---')
L.extend('  ' + b[:160] for b in snap('pm13_a')[:12])

# 展开诊断信息（点含「诊断信息」的节点）
for nd, b in dn('pm13_b'):
    if '诊断信息' in b and nd is not None:
        pi.tap(nd['cx'], nd['cy'], 2.0)
        break
time.sleep(1.2)
L.append('--- 展开诊断信息后 ---')
L.extend('  ' + b[:400] for b in snap('pm13_c')[:14])
W.shot('pm13_01_diag')

# 找删除入口：点服务器行 → 看是否出现删除/编辑
row = None
for nd, b in dn('pm13_d'):
    if 'probe-http' in b and 'URL' in b and nd is not None:
        row = (nd, b)
        break
L.append('服务器行 = %r' % ((None if row is None else (list(row[0]['box']), row[1][:80])),))
if row is not None:
    pi.tap(row[0]['cx'], row[0]['cy'], 2.0)
    time.sleep(1.2)
    L.append('--- 点行后 ---')
    L.extend('  ' + b[:200] for b in snap('pm13_e')[:14])
    W.shot('pm13_02_row')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
