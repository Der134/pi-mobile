# -*- coding: utf-8 -*-
"""V2：修复后逐项复验（P3→sRGB 后比色）。

① 22 暗：模型键 / 次级胶囊 / 引擎栏徽标  vs 稿
② 21 亮：同上（回归，应保持不变）
③ 19/20：引擎栏徽标 vs 稿
④ 工具卡「执行成功」徽标（21）vs 稿（应 = accent 实底）
"""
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
ID = {19: 'brutalism', 20: 'skeuomorphic', 21: 'pipoc', 22: 'pipog'}
TAG = {19: 'fixed', 20: 'fixed', 21: 'light', 22: 'dark'}
SH = tp.SHOTS


def dev(n):
    return p3_to_srgb(os.path.join(SH, 'post_L%02d_%s_4pane.png' % (n, TAG[n])))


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
    n = 0
    for x in range(int(x0 * k), int(x1 * k)):
        for y in range(int((y0 + off) * k), int((y1 + off) * k)):
            c[px[x, y][:3]] += 1
            n += 1
    col, cnt = c.most_common(1)[0]
    return col, round(cnt / n, 3)


ELEMS = {
    '模型键': (360, 585, 50, 73),
    '思考键': (592, 665, 50, 73),
    '指标胶囊': (780, 970, 50, 73),
}

print('## ① 22 pipog 暗变体（修复后）\n')
print('| 元素 | 稿 | 机 | Δ | 判定 |')
print('|---|---|---|---|---|')
dev22 = dev(22)
ren22 = Image.open(os.path.join(REND, 'pipog_tablet_wide_4pane.png')).convert('RGB')
for lb, (x0, x1, y0, y1) in ELEMS.items():
    a, _ = mode(ren22, x0, x1, y0, y1)
    b, share = mode(dev22, x0, x1, y0, y1, S, OFF)
    d = pi.dmax(a, b)
    print('| %s | %s | %s（占 %.2f） | %s | %s |' % (pi.hexs(a), '', pi.hexs(b), share, d,
                                                   'HIT' if d <= 10 else 'MISS'))
a = med(ren22, 1232, 34, 4)
b = med(dev22, 1232, 34, 8, S, OFF)
print('| 引擎栏徽标 | %s | %s | %s | %s |' % (pi.hexs(a), pi.hexs(b), pi.dmax(a, b),
                                              'HIT' if pi.dmax(a, b) <= 10 else 'MISS'))

print('\n## ② 21 pipoc 亮变体（回归）\n')
print('| 元素 | 稿 | 机 | Δ | 判定 |')
print('|---|---|---|---|---|')
dev21 = dev(21)
ren21 = Image.open(os.path.join(REND, 'pipoc_tablet_wide_4pane.png')).convert('RGB')
for lb, (x0, x1, y0, y1) in ELEMS.items():
    a, _ = mode(ren21, x0, x1, y0, y1)
    b, share = mode(dev21, x0, x1, y0, y1, S, OFF)
    d = pi.dmax(a, b)
    print('| %s | %s | %s（占 %.2f） | %s | %s |' % (lb, pi.hexs(a), pi.hexs(b), share, d,
                                                   'HIT' if d <= 10 else 'MISS'))
a = med(ren21, 1232, 34, 4)
b = med(dev21, 1232, 34, 8, S, OFF)
print('| 引擎栏徽标 | %s | %s | %s | %s |' % (pi.hexs(a), pi.hexs(b), pi.dmax(a, b),
                                              'HIT' if pi.dmax(a, b) <= 10 else 'MISS'))

print('\n## ③ 19 / 20 引擎栏徽标\n')
print('| 套 | 稿 | 机 | Δ | 判定 |')
print('|---|---|---|---|---|')
for n in (19, 20):
    ren = Image.open(os.path.join(REND, '%s_tablet_wide_4pane.png' % ID[n])).convert('RGB')
    a = med(ren, 1232, 34, 4)
    b = med(dev(n), 1232, 34, 8, S, OFF)
    print('| %02d | %s | %s | %s | %s |' % (n, pi.hexs(a), pi.hexs(b), pi.dmax(a, b),
                                            'HIT' if pi.dmax(a, b) <= 10 else 'MISS'))

print('\n## ④ 工具卡「执行成功」徽标（21 亮，真机截图）\n')
tc = p3_to_srgb(os.path.join(SH, 'post_toolcard_21.png'))
px = tc.load()
best = None
for y in range(80, tc.size[1]):
    cur, cnt, start = None, 0, None
    for x in range(int(700 * S), int(975 * S)):
        v = px[x, y][:3]
        if pi.dmax(v, (0xD9, 0x77, 0x57)) <= 12:
            if cur is None:
                cur, cnt, start = v, 1, x
            else:
                cnt += 1
        else:
            if cur is not None and cnt >= 60 and (best is None or cnt > best[3]):
                best = (cur, start, x - 1, cnt, y)
            cur, cnt = None, 0
    if cur is not None and cnt >= 60 and (best is None or cnt > best[3]):
        best = (cur, start, int(975 * S), cnt, y)
if best:
    col, x0, x1, cnt, y = best
    print('真机工具卡徽标底色 = %s（x %d..%d px, y %d, 宽 %d px = %.0f dp）' % (
        pi.hexs(col), x0, x1, y, cnt, cnt / S))
    print('对照：pipoc `accent` = %s，稿 ≈ 同色 ⇒ %s' % (
        pi.hexs(pi.spec(21)['accent']), 'HIT' if pi.dmax(col, pi.spec(21)['accent']) <= 12 else 'MISS'))
else:
    print('!! 未在 x 700..975dp 找到 accent 色横带（工具卡徽标），需目视确认')
    print('   截图上是否有工具卡：见 shots/post_toolcard_21.png')
