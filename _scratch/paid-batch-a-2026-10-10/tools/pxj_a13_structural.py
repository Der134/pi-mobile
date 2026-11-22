# -*- coding: utf-8 -*-
"""PXJ：A13 结构级复核 —— 对每个缺失色：稿占比/bbox ↔ 真机**同族色块**（Δ≤40 最好匹配）占比/bbox。
判据：真机有同族块 ⇒ 给 Δ 与占比差；真机无匹配 ⇒ 记为「该色块在真机缺失」。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxj.txt'

CASES = [('skeuomorphic', '482810'), ('bento', '0050D8'), ('neubrutalism', 'F8D830'),
         ('flat', '0088E8'), ('dimensional', '0060F0'), ('memphis', 'F8C848'),
         ('vaporwave', '000080'), ('aurora', '004040')]


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def h(c):
    return '#%02X%02X%02X' % c


def share_bbox(im, target, tol):
    w, hh = im.size
    n = tot = 0
    xs, ys = [], []
    for y in range(0, hh, 3):
        for x in range(0, w, 3):
            tot += 1
            if dist(im.getpixel((x, y)), target) <= tol:
                n += 1
                xs.append(x)
                ys.append(y)
    if n == 0:
        return 0.0, None
    return n / tot, (min(xs), min(ys), max(xs), max(ys))


def best_match(im, target, tol=40):
    """返回 (best_share, best_color, bbox, best_delta)：在 Δ≤tol 的像素里取**众数色**为 best_color。"""
    w, hh = im.size
    cnt = {}
    tot = 0
    for y in range(0, hh, 3):
        for x in range(0, w, 3):
            tot += 1
            c = im.getpixel((x, y))
            if dist(c, target) <= tol:
                k = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
                cnt[k] = cnt.get(k, 0) + 1
    if not cnt:
        return 0.0, None, None, None
    best = max(cnt.items(), key=lambda kv: kv[1])[0]
    return sum(cnt.values()) / tot, best, None, dist(best, target)


L = ['=== PXJ A13 结构级复核（稿 target ↔ 真机同族块 Δ≤40）===',
     '%-13s %-8s %-7s %-9s %-7s %-22s %6s' % ('theme', '稿色', '稿占比', '真机匹配', '真机占比', '真机众数色', 'Δ')]
for tid, hexs in CASES:
    rend = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    shot = os.path.join(SHOTS, 'a13g_%s_engine.png' % tid)
    if not (os.path.exists(rend) and os.path.exists(shot)):
        L.append('%-13s 缺图' % tid)
        continue
    ren = p3_to_srgb(rend).convert('RGB')
    dev = Image.open(shot).convert('RGB')
    target = tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))
    rs, _ = share_bbox(ren, target, 12)
    ds, dc, _, dd = best_match(dev, target)
    if dc is None:
        L.append('%-13s %-8s %6.1f%%  —— 真机无同族块（Δ>40）' % (tid, '#' + hexs, rs * 100))
    else:
        L.append('%-13s %-8s %6.1f%%  %-9s %6.1f%%  %-22s %6.1f  %s' % (
            tid, '#' + hexs, rs * 100, '有', ds * 100, h(dc) + ' (Δ≤40 内众数)', dd,
            '占比接近 ✓' if abs(ds - rs) < 0.03 else '占比差 %.1f%%' % ((rs - ds) * 100)))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2200])
