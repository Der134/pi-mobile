# -*- coding: utf-8 -*-
"""PY4：色彩管线对照实验 —— 同一锚点、同一元素，分别用
  (A) 稿 P3→sRGB 转换后比对（既有口径）
  (B) 稿**不做转换**直接比对（把稿当 sRGB）
比较两者 Δ，判断「高饱和元素偏差」是否来自色彩管线而非主题数据。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\py4.txt'
THEMES = ['bento', 'flat', 'neubrutalism', 'memphis', 'skeuomorphic', 'vaporwave']


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def mode_color(im, x0, y0, x1, y1, step=2):
    cnt = {}
    for y in range(max(0, y0), min(im.height, y1), step):
        for x in range(max(0, x0), min(im.width, x1), step):
            c = im.getpixel((x, y))
            k = (c[0] // 8 * 8, c[1] // 8 * 8, c[2] // 8 * 8)
            cnt[k] = cnt.get(k, 0) + 1
    return max(cnt.items(), key=lambda kv: kv[1])[0] if cnt else None


def row_sat(im, y, x0, x1, step=6):
    px = [im.getpixel((x, y)) for x in range(x0, x1, step)]
    return sum(max(c) - min(c) for c in px) / len(px)


def find_strip(im, thr=55):
    x0, x1 = int(im.width * 0.08), int(im.width * 0.95)
    run = None
    for y in range(0, int(im.height * 0.40), 2):
        s = row_sat(im, y, x0, x1)
        if s >= thr and run is None:
            run = y
        elif s < thr and run is not None:
            if y - run >= im.height * 0.02:
                return run, y
            run = None
    return (run, int(im.height * 0.40)) if run is not None else (None, None)


def cells(im, y0, y1, jump=45, min_w_frac=0.06):
    w = im.width
    x0b = int(w * 0.06)
    out = []
    start = x0b
    prev = None
    for x in range(x0b, w, 2):
        c = mode_color(im, x, y0, min(x + 2, w), y1, 2)
        if prev is None:
            prev = c
            continue
        if dist(prev, c) > jump:
            if x - start >= w * min_w_frac:
                out.append((start, x))
            start = x
        prev = c
    if w - start >= w * min_w_frac:
        out.append((start, w))
    return out


L = ['=== PY4 色彩管线对照（同锚点同元素）===',
     '%-13s %-4s %-9s %-9s %6s | %-9s %-9s %6s' % ('theme', '格', '稿(P3→sRGB)', '真机', 'ΔA', '稿(不转)', '真机', 'ΔB')]
sumA = sumB = n = 0
sats = []
for tid in THEMES:
    rp = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    sp = os.path.join(SHOTS, 'a13g_%s_engine.png' % tid)
    if not (os.path.exists(rp) and os.path.exists(sp)):
        L.append('%-13s 缺图' % tid)
        continue
    A = p3_to_srgb(rp).convert('RGB')
    B = Image.open(rp).convert('RGB')
    dev = Image.open(sp).convert('RGB')
    rAy0, rAy1 = find_strip(A)
    rBy0, rBy1 = find_strip(B)
    dy0, dy1 = find_strip(dev)
    if None in (rAy0, rBy0, dy0):
        L.append('%-13s 条带未检出' % tid)
        continue
    for i, (ca, cb, cd) in enumerate(zip(cells(A, rAy0, rAy1), cells(B, rBy0, rBy1), cells(dev, dy0, dy1))):
        ma = mode_color(A, ca[0], rAy0, ca[1], rAy1)
        mb = mode_color(B, cb[0], rBy0, cb[1], rBy1)
        md = mode_color(dev, cd[0], dy0, cd[1], dy1)
        da, db = dist(ma, md), dist(mb, md)
        sumA += da
        sumB += db
        n += 1
        sats.append((max(mb) - min(mb), da, db))
        L.append('%-13s %-4d %-9s %-9s %6.1f | %-9s %-9s %6.1f' % (tid, i + 1, h(ma), h(md), da, h(mb), h(md), db))
if n:
    L.append('')
    L.append('平均 Δ：A(P3→sRGB) = %.1f ；B(不转换) = %.1f ；样本 %d 格' % (sumA / n, sumB / n, n))
    hi = [x for x in sats if x[0] >= 120]
    if hi:
        L.append('高饱和格（饱和度≥120，%d 个）：平均 ΔA=%.1f、ΔB=%.1f' % (
            len(hi), sum(x[1] for x in hi) / len(hi), sum(x[2] for x in hi) / len(hi)))
    lo = [x for x in sats if x[0] < 60]
    if lo:
        L.append('低饱和格（饱和度<60，%d 个）：平均 ΔA=%.1f、ΔB=%.1f' % (
            len(lo), sum(x[1] for x in lo) / len(lo), sum(x[2] for x in lo) / len(lo)))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2600])
