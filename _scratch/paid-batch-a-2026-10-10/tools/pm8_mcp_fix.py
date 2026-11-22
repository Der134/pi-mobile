# -*- coding: utf-8 -*-
"""PM8：修正填写（每次点击前重新 dump）→ 提交「保存并重启引擎生效」→ 验证列表 + 服务器侧真实握手。"""
import io
import sys
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)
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


def find(pred, tag):
    for nd, b in dn(tag):
        if pred(nd, b):
            return nd, b
    return None, None


def clear_and_type(nd, text):
    pi.tap(nd['cx'], nd['cy'], 1.0)
    pi.sh('input', 'keyevent', '123')
    for _ in range(60):
        pi.sh('input', 'keyevent', '67')
    time.sleep(0.5)
    pi.sh('input', 'text', text)
    time.sleep(0.8)


def log_tail(n=8):
    try:
        return io.open(LOG, encoding='utf-8', errors='ignore').read().strip().split('\n')[-n:]
    except Exception:
        return []


tp.log('=== PM8 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

# ① 清空并重填「服务器标识」
f1, b1 = find(lambda n, s: 'probe-http' in s or '服务器标识' in s, 'pm8_f1')
tp.log('① 标识字段 = %r' % ((None if f1 is None else (list(f1['box']), b1[:50])),))
if f1 is not None:
    clear_and_type(f1, NAME)

# ② 重新 dump 后填 URL（键盘已开，坐标会变）
f2, b2 = find(lambda n, s: 'api.example.com' in s or s.startswith('URL') or 'Streamable' in s, 'pm8_f2')
tp.log('② URL 字段 = %r' % ((None if f2 is None else (list(f2['box']), b2[:60])),))
if f2 is not None:
    clear_and_type(f2, URL)

tp.log('③ 当前表单文本 = %s' % [b[:70] for nd, b in dn('pm8_now') if b][:8])
W.shot('pm8_01_filled')

# ③ 重新 dump 找保存按钮
btn, bbtn = find(lambda n, s: '保存' in s, 'pm8_btn')
tp.log('④ 保存按钮 = %r' % ((None if btn is None else (list(btn['box']), bbtn[:40])),))
if btn is not None:
    pi.tap(btn['cx'], btn['cy'], 2.5)
time.sleep(2.0)
W.shot('pm8_02_submitted')
tp.log('⑤ 提交后页面文本 = %s' % [b[:80] for nd, b in dn('pm8_after') if b][:10])
tp.log('⑥ MCP 服务器日志（末 8 行）:')
for l in log_tail():
    print('   ', l[:130])
tp.log('done')
