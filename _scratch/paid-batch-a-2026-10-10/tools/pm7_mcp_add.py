# -*- coding: utf-8 -*-
"""PM7：填写并提交 MCP HTTP 服务器（名称 probe-http / URL http://127.0.0.1:8899/mcp）→ 验证列表出现该条目。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
NAME_FIELD = (1600, 1506)
URL_FIELD = (1600, 1689)
SUBMIT = (1600, 2031)
LOG = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\mcp_server.log'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('(dump %s 失败 %s)' % (tag, e))
        return []


def seen_log():
    try:
        return io.open(LOG, encoding='utf-8', errors='ignore').read().strip().split('\n')[-6:]
    except Exception:
        return []


tp.log('=== PM7 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

pi.tap(*NAME_FIELD, 1.0)
pi.sh('input', 'text', 'probe-http')
time.sleep(0.6)
pi.tap(*URL_FIELD, 1.0)
pi.sh('input', 'text', 'http://127.0.0.1:8899/mcp')
time.sleep(0.8)
W.shot('pm7_01_filled')
tp.log('填写后表单文本: %s' % [b[:60] for nd, b in dn('pm7_filled') if b][:6])

# 提交（用新 dump 的按钮坐标）
btn = None
for nd in pi.clickables(pi.dump('pm7_btn')):
    if nd['box'][1] > 1950 and (nd['box'][2] - nd['box'][0]) > 1000:
        btn = nd
        break
tp.log('提交按钮 = %r' % ((None if btn is None else list(btn['box'])),))
if btn is not None:
    pi.tap(btn['cx'], btn['cy'], 2.5)
else:
    pi.tap(*SUBMIT, 2.5)
time.sleep(2.0)
W.shot('pm7_02_after_submit')
rows = [b[:90] for nd, b in dn('pm7_list') if b]
tp.log('提交后页面文本（前 10）:')
for r in rows[:10]:
    print('   ', r)
tp.log('服务器日志（末 6 行）:')
for l in seen_log():
    print('   ', l[:120])
tp.log('done')
