# -*- coding: utf-8 -*-
"""PM5：点「添加 Server」→ 探测表单字段与按钮（只探测，不改配置）。"""
import sys
import time

import tp
import pi
import w2_walkthrough as W

LAND = (3200, 2136)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('(dump %s 失败 %s)' % (tag, e))
        return []


tp.log('=== PM5 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

add = None
for nd in pi.clickables(pi.dump('pm5_page')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    if '添加' in b and 'Server' in b:
        add = (nd, b)
        break
tp.log('「添加 Server」= %r' % ((None if add is None else (list(add[0]['box']), add[1])),))
if add is not None:
    pi.tap(add[0]['cx'], add[0]['cy'], 2.0)
    W.shot('pm5_01_form')
    tp.log('表单文本:')
    for nd, b in dn('pm5_form')[:20]:
        if b:
            print('   ', list(nd['box']), 'clk=%s' % nd.get('clickable'), b[:110])
    tp.log('表单可点项:')
    for nd in pi.clickables(pi.dump('pm5_clk')):
        b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
        print('   ', list(nd['box']), b[:80])
tp.log('done')
