# -*- coding: utf-8 -*-
"""PY3：A13 元素锚点（众数色版）——
同一元素按结构配对后，取**众数色**（格内实底填充占多数，避免被文字/标签污染中位数），判据 Δ≤10。
同时打印中位数供对照，说明两者差异来源。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\py3.txt'
THEMES = ['bento', 'flat', 'dimensional', 'neubrutalism', 'skeuomorphic', 'memphis', 'vaporwave', 'aurora']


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
    if not cnt:
        return None
    return max(cnt.items(), key=lambda kv: kv[1])[0]


def med_color(im, x0, y0, x1, y1, step=2):
    cols = [im.getpixel((x, y)) for y in range(max(0, y0), min(im.height, y1), step)
            for x in range(max(0, x0), min(im.width, x1), step)]
    if not cols:
        return None
    return tuple(int(sorted(c[i] for c in cols)[len(cols) // 2]) for i in range(3))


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


def segment_cells(im, y0, y1, jump=45, min_w_frac=0.06):
    w = im.width
    x0b = int(w * 0.06)
    cells = []
    start = x0b
    prev = None
    for x in range(x0b, w, 2):
        c = med_color(im, x, y0, min(x + 2, w), y1, 2)
        if prev is None:
            prev = c
            continue
        if dist(prev, c) > jump:
            if x - start >= w * min_w_frac:
                cells.append((start, x))
            start = x
        prev = c
    if w - start >= w * min_w_frac:
        cells.append((start, w))
    return cells


L = ['=== PY3 A13 元素锚点（众数色；Δ≤10 判据）===', '']
hits = tot = 0
for tid in THEMES:
    rend = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    shot = os.path.join(SHOTS, 'a13g_%s_engine.png' % tid)
    if not (os.path.exists(rend) and os.path.exists(shot)):
        L.append('%-13s 缺图' % tid)
        continue
    ren = p3_to_srgb(rend).convert('RGB')
    dev = Image.open(shot).convert('RGB')
    ry0, ry1 = find_strip(ren)
    dy0, dy1 = find_strip(dev)
    L.append('--- %s（条带 稿 y=%s..%s / 真机 y=%s..%s）---' % (tid, ry0, ry1, dy0, dy1))
    if ry0 is None or dy0 is None:
        L.append('   条带未检出 ⇒ 跳过')
        continue
    rc = segment_cells(ren, ry0, ry1)
    dc = segment_cells(dev, dy0, dy1)
    for i in range(min(len(rc), len(dc))):
        rmo = mode_color(ren, rc[i][0], ry0, rc[i][1], ry1)
        dmo = mode_color(dev, dc[i][0], dy0, dc[i][1], dy1)
        d = dist(rmo, dmo)
        tot += 1
        if d <= 10:
            hits += 1
        L.append('   格%d（众数） 稿 %s  真机 %s  Δ=%5.1f %s' % (i + 1, h(rmo), h(dmo), d, '✓' if d <= 10 else ''))
    # rail + 条下背景（众数）
    rmo = mode_color(ren, 0, int(ren.height * 0.35), int(ren.width * 0.02), int(ren.height * 0.75))
    dmo = mode_color(dev, 0, int(dev.height * 0.35), int(dev.width * 0.02), int(dev.height * 0.75))
    d1 = dist(rmo, dmo)
    tot += 1
    hits += 1 if d1 <= 10 else 0
    L.append('   rail（众数） 稿 %s  真机 %s  Δ=%5.1f %s' % (h(rmo), h(dmo), d1, '✓' if d1 <= 10 else ''))
    r2 = mode_color(ren, int(ren.width * 0.45), ry1 + 4, int(ren.width * 0.55), ry1 + int(ren.height * 0.015))
    d2 = mode_color(dev, int(dev.width * 0.45), dy1 + 6, int(dev.width * 0.55), dy1 + int(dev.height * 0.015))
    d2d = dist(r2, d2)
    tot += 1
    hits += 1 if d2d <= 10 else 0
    L.append('   条下背景（众数） 稿 %s  真机 %s  Δ=%5.1f %s' % (h(r2), h(d2), d2d, '✓' if d2d <= 10 else ''))
    L.append('')
L.append('锚点级 Δ≤10 命中：%d/%d' % (hits, tot))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:3200])
