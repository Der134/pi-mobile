# -*- coding: utf-8 -*-
"""PM18：复查分叉结果（会话数是否 +1）+ 清理本轮探针会话（A3SMALL 系列）+ 撤夹具。"""
import io
import time

import tp
import pi
import w2_walkthrough as W

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pm18.txt'
RAIL_SESSIONS = (95, 463)


def dn(tag):
    try:
        return [(nd, ((nd.get('content-desc') or '') + (nd.get('text') or '')).replace('&#10;', ' ').strip())
                for nd in pi.nodes(pi.dump(tag))]
    except Exception as e:
        return [(None, '(dump %s 失败 %s)' % (tag, e))]


def cards(tag):
    pi.tap(*RAIL_SESSIONS, 1.8)
    return [(nd, b) for nd, b in dn(tag) if nd is not None and nd.get('clickable') == 'true' and '·' in b]


def long_press(x, y, ms=900):
    pi.sh('input', 'swipe', x, y, x, y, ms)
    time.sleep(1.6)


L = []
L.append('=== PM18 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
pi.awake_foreground()

cs = cards('pm18_now')
L.append('当前会话数 = %d' % len(cs))
for nd, b in cs[:6]:
    L.append('   ' + b[:70])

# 清理 A3SMALL 系列（导入 + 克隆 + 分叉）
removed = 0
for _ in range(6):
    cs = cards('pm18_del')
    tgt = None
    for nd, b in cs:
        if 'A3SMALL' in b:
            tgt = nd
            break
    if tgt is None:
        break
    long_press(tgt['cx'], tgt['cy'])
    done = False
    for nd, b in dn('pm18_menu'):
        if b == '删除会话' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.4)
            done = True
            break
    if not done:
        break
    for nd, b in dn('pm18_confirm'):
        if b == '删除' and nd is not None:
            pi.tap(nd['cx'], nd['cy'], 1.8)
            removed += 1
            break
L.append('清理 A3SMALL 会话数 = %d' % removed)
cs2 = cards('pm18_after')
L.append('清理后会话数 = %d' % len(cs2))
for nd, b in cs2[:8]:
    L.append('   ' + b[:70])
W.shot('pm18_01_cleaned')

pi.sh('rm', '-f', '/sdcard/Download/a3small.jsonl')
L.append('sdcard a3small 残留 = %d' % pi.sh('ls', '/sdcard/Download/').count('a3small'))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
