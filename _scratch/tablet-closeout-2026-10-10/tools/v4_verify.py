# -*- coding: utf-8 -*-
"""V4：修复后复验（窄窗取众数，避免跨元素污染）+ 工具卡徽标定位。"""
import os
import sys
from collections import Counter

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
import tp
from p3cmp import p3_to_srgb

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
S, OFF = 2.5, 31
SH = tp.SHOTS
ID = {19: 'brutalism', 20: 'skeuomorphic', 21: 'pipoc', 22: 'pipog'}
TAG = {19: 'fixed', 20: 'fixed', 21: 'light', 22: 'dark'}


def dev(n, name=None):
    return p3_to_srgb(os.path.join(SH, name or 'post_L%02d_%s_4pane.png' % (n, TAG[n])))


def med(img, cx, cy, r=5, k=1.0, off=0):
    px = img.load()
    vals = [px[x, y][:3]
            for x in range(int((cx - r) * k), int((cx + r) * k))
            for y in range(int((cy - r + off) * k), int((cy + r + off) * k))]
    vals.sort()
    return vals[len(vals) // 2]


def mode(img, x0, x1, y0, y1, k=1.0, off=0):
    px = img.load()
    c = Counter()
    for x in range(int(x0 * k), int(x1 * k)):
        for y in range(int((y0 + off) * k), int((y1 + off) * k)):
            c[px[x, y][:3]] += 1
    return c.most_common(1)[0][0]


# 窄窗：确保落在元素内部（不跨到画布），两侧同一窗口
ELEMS = [('model chip', 380, 520, 55, 70), ('thinking chip', 600, 625, 55, 70),
         ('metric pills', 900, 955, 55, 70)]


def table(n):
    ren = Image.open(os.path.join(REND, '%s_tablet_wide_4pane.png' % ID[n])).convert('RGB')
    d = dev(n)
    print('### %02d %s (device = post_L%02d_%s)' % (n, ID[n], n, TAG[n]))
    print('| element | render | device | dmax | verdict |')
    print('|---|---|---|---|---|')
    for lb, x0, x1, y0, y1 in ELEMS:
        a = mode(ren, x0, x1, y0, y1)
        b = mode(d, x0, x1, y0, y1, S, OFF)
        dd = pi.dmax(a, b)
        print('| %s | %s | %s | %s | %s |' % (lb, pi.hexs(a), pi.hexs(b), dd,
                                               'HIT' if dd <= 10 else 'MISS'))
    a = med(ren, 1232, 34, 4)
    b = med(d, 1232, 34, 8, S, OFF)
    dd = pi.dmax(a, b)
    print('| engine badge | %s | %s | %s | %s |' % (pi.hexs(a), pi.hexs(b), dd,
                                                    'HIT' if dd <= 10 else 'MISS'))
    print()


print('# V4 修复后逐项复验（v1.2.14, P3->sRGB）\n')
for n in (22, 21, 19, 20):
    table(n)

print('### tool card badge (21 light, post_toolcard_21b.png)\n')
tc = dev(21, 'post_toolcard_21b.png')
px = tc.load()
acc = pi.spec(21)['accent']
found = []
for y in range(int(200 * S), int(400 * S)):
    cur, cnt, start = None, 0, None
    for x in range(int(760 * S), int(975 * S)):
        v = px[x, y][:3]
        if pi.dmax(v, acc) <= 14:
            if cur is None:
                cur, cnt, start = v, 1, x
            else:
                cnt += 1
        else:
            if cur is not None and 100 <= cnt <= 400:
                found.append((cnt, start, x - 1, y, cur))
            cur, cnt = None, 0
found.sort(reverse=True)
if found:
    cnt, x0, x1, y, col = found[0]
    print('tool badge: color=%s width=%.0fdp at y=%d (x %.0f..%.0f dp)' % (
        pi.hexs(col), cnt / S, y, x0 / S, x1 / S))
    print('render pipoc accent = %s -> dmax=%s => %s' % (
        pi.hexs(acc), pi.dmax(col, acc), 'HIT' if pi.dmax(col, acc) <= 14 else 'MISS'))
else:
    print('!! 未定位到工具卡徽标（检查截图）')
