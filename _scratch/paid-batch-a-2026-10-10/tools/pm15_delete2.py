# -*- coding: utf-8 -*-
"""PM15：关掉暴露策略弹层 → 删除 probe-http → 复核清空。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm15.txt'


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def snap(tag):
    return [b for nd, b in dn(tag) if b]


def tap_text(needle, tag):
    for nd, b in dn(tag):
        if needle in b and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 2.0)
            return b[:30]
    return None


L = []
L.append('=== PM15 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

pi.tap(1600, 400, 1.6)                      # 点弹层外空白关闭
L.append('关弹层后：')
L.extend('  ' + b[:100] for b in snap('pm15_a')[:10])

r = tap_text('删除', 'pm15_b')
L.append('点「删除」-> %r' % (r,))
time.sleep(1.5)
L.append('点删除后：')
L.extend('  ' + b[:120] for b in snap('pm15_c')[:12])
W.shot('pm15_01_confirm')

# 如有确认框
for lbl in ('确认删除', '删除', '确定'):
    got = None
    for nd, b in dn('pm15_d'):
        if b == lbl and nd is not None:
            got = nd
            break
    if got is not None:
        pi.tap(got['cx'], got['cy'], 2.0)
        L.append('已点确认：%s' % lbl)
        break
time.sleep(1.8)
L.append('删除后管理页：')
L.extend('  ' + b[:140] for b in snap('pm15_e')[:12])
W.shot('pm15_02_deleted')

io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
