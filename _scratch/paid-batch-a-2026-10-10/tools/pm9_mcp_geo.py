# -*- coding: utf-8 -*-
"""PM9：按几何定位弹层字段 → 正确填写并提交 MCP HTTP 服务器。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

LOG = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\tools\mcp_server.log'
NAME = 'probe-http'
URL = 'http://127.0.0.1:8899/mcp'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('(dump %s 失败 %s)' % (tag, e))
        return []


def wide_clickables(tag):
    out = []
    for nd in pi.clickables(pi.dump(tag)):
        w = nd['box'][2] - nd['box'][0]
        if 1000 < w < 1600 and nd['box'][0] > 700 and nd['box'][1] > 350 and nd['box'][3] < 2136:
            out.append((nd, w))
    return sorted(out, key=lambda t: t[0]['box'][1])


def clear_type(nd, text):
    pi.tap(nd['cx'], nd['cy'], 1.0)
    pi.sh('input', 'keyevent', '123')
    for _ in range(60):
        pi.sh('input', 'keyevent', '67')
    time.sleep(0.4)
    pi.sh('input', 'text', text)
    time.sleep(0.8)


def log_tail(n=6):
    try:
        return io.open(LOG, encoding='utf-8', errors='ignore').read().strip().split('\n')[-n:]
    except Exception:
        return []


tp.log('=== PM9 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

items = wide_clickables('pm9_a')
tp.log('弹层宽可点框: %s' % [list(nd['box']) for nd, _ in items])
if len(items) >= 2:
    clear_type(items[0][0], NAME)
    items2 = wide_clickables('pm9_b')
    tp.log('重 dump 后: %s' % [list(nd['box']) for nd, _ in items2])
    if len(items2) >= 2:
        clear_type(items2[1][0], URL)
    tp.log('填后表单 = %s' % [b[:70] for nd, b in dn('pm9_c') if b][:9])
    W.shot('pm9_01_filled')
    btn = None
    for nd, b in dn('pm9_d'):
        if '保存' in b:
            btn = (nd, b)
            break
    tp.log('保存按钮 = %r' % ((None if btn is None else (list(btn[0]['box']), btn[1][:30])),))
    if btn is not None:
        pi.tap(btn[0]['cx'], btn[0]['cy'], 2.5)
        time.sleep(2.0)
    W.shot('pm9_02_after')
    after = [b[:90] for nd, b in dn('pm9_e') if b]
    tp.log('提交后文本 = %s' % after[:10])
    tp.log('Scrim 仍在（弹层未关） = %s' % any('Scrim' in b for b in after))
else:
    tp.log('!! 没找到字段（弹层可能已关）')
tp.log('MCP 服务器日志（末 6 行）:')
for l in log_tail():
    print('   ', l[:130])
tp.log('done')
