# -*- coding: utf-8 -*-
"""PM6：选「添加 HTTP Server」→ 探测 HTTP 表单字段/按钮（只探测）。"""
import sys
import time

import tp
import pi

LAND = (3200, 2136)
HTTP_OPT = (2970, 308)          # 「添加 HTTP Server」菜单项


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        tp.log('(dump %s 失败 %s)' % (tag, e))
        return []


tp.log('=== PM6 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()
pi.tap(*HTTP_OPT, 2.0)
tp.log('表单文本:')
for nd, b in dn('pm6_form')[:24]:
    if b:
        print('   ', list(nd['box']), 'clk=%s' % nd.get('clickable'), b[:120])
tp.log('表单可点项:')
for nd in pi.clickables(pi.dump('pm6_clk')):
    b = ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip()
    print('   ', list(nd['box']), b[:90])
import w2_walkthrough as W
W.shot('pm6_01_httpform')
tp.log('done')
