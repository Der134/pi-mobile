# -*- coding: utf-8 -*-
"""PY2：A13 元素锚点（自适应版）
 ① 自动定位「遥测条」：逐行算饱和度均值，取顶部 40% 内第一个持续 ≥2.5% 高度的高饱和行带；
 ② 跳过左侧 rail（宽度取整图宽的 6%）；③ 带内按颜色跳变切格，按左→右顺序与稿配对。
另外给 rail / 页背景 / 首卡面三个静态锚点（用**各自检测到的条带**做相对定位）。"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\py2.txt'
THEMES = ['bento', 'flat', 'dimensional', 'neubrutalism', 'skeuomorphic', 'memphis', 'vaporwave', 'aurora']


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def med(im, x0, y0, x1, y1, step=3):
    cols = [im.getpixel((x, y)) for y in range(max(0, y0), min(im.height, y1), step)
            for x in range(max(0, x0), min(im.width, x1), step)]
    if not cols:
        return None
    return tuple(int(sorted(c[i] for c in cols)[len(cols) // 2]) for i in range(3))


def row_sat(im, y, x0, x1, step=6):
    px = [im.getpixel((x, y)) for x in range(x0, x1, step)]
    return sum(max(c) - min(c) for c in px) / len(px)


def find_strip(im):
    """返回 (y0, y1)：顶部 40% 内第一个「高饱和且持续」的行带。"""
    x0, x1 = int(im.width * 0.08), int(im.width * 0.95)
    sat = [(y, row_sat(im, y, x0, x1)) for y in range(0, int(im.height * 0.40), 2)]
    thr = 55
    run = None
    for y, s in sat:
        if s >= thr and run is None:
            run = y
        elif s < thr and run is not None:
            if y - run >= im.height * 0.025:
                return run, y
            run = None
    if run is not None:
        return run, int(im.height * 0.40)
    return None, None


def segment_cells(im, y0, y1, jump=45, min_w_frac=0.06):
    w = im.width
    x0b = int(w * 0.06)
    cells = []
    start = x0b
    prev = None
    for x in range(x0b, w, 2):
        c = med(im, x, y0, min(x + 2, w), y1, 2)
        if prev is None:
            prev = c
            continue
        if dist(prev, c) > jump:
            if x - start >= w * min_w_frac:
                cells.append((start, x, med(im, start, y0, x, y1)))
            start = x
            prev = c
        else:
            prev = c
    if w - start >= w * min_w_frac:
        cells.append((start, w, med(im, start, y0, w, y1)))
    return cells


L = ['=== PY2 A13 元素锚点（自适应条带定位；Δ≤10 判据）===', '']
tot_ok = tot = 0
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
    L.append('--- %s ---' % tid)
    L.append('   条带：稿 y=%s..%s（%.1f%%高）/ 真机 y=%s..%s（%.1f%%高）' % (
        ry0, ry1, 100 * ((ry1 - ry0) / ren.height) if ry0 is not None else 0,
        dy0, dy1, 100 * ((dy1 - dy0) / dev.height) if dy0 is not None else 0))
    if ry0 is None or dy0 is None:
        L.append('   条带未检出 ⇒ 跳过')
        continue
    rc = segment_cells(ren, ry0, ry1)
    dc = segment_cells(dev, dy0, dy1)
    L.append('   格数：稿 %d / 真机 %d' % (len(rc), len(dc)))
    for i in range(min(len(rc), len(dc))):
        d = dist(rc[i][2], dc[i][2])
        tot += 1
        if d <= 10:
            tot_ok += 1
        L.append('   格%d 稿 %s(w %d%%)  真机 %s(w %d%%)  Δ=%5.1f %s' % (
            i + 1, h(rc[i][2]), round(100 * (rc[i][1] - rc[i][0]) / ren.width),
            h(dc[i][2]), round(100 * (dc[i][1] - dc[i][0]) / dev.width), d, '✓' if d <= 10 else ''))
    # 静态锚点：rail（最左 2%）、条带下方画布
    r_rail = med(ren, 0, int(ren.height * 0.35), int(ren.width * 0.02), int(ren.height * 0.75))
    d_rail = med(dev, 0, int(dev.height * 0.35), int(dev.width * 0.02), int(dev.height * 0.75))
    d_rail_d = dist(r_rail, d_rail)
    tot += 1
    tot_ok += 1 if d_rail_d <= 10 else 0
    L.append('   rail  稿 %s  真机 %s  Δ=%5.1f %s' % (h(r_rail), h(d_rail), d_rail_d, '✓' if d_rail_d <= 10 else ''))
    r_bg = med(ren, int(ren.width * 0.45), ry1 + 4, int(ren.width * 0.55), ry1 + int(ren.height * 0.015))
    d_bg = med(dev, int(dev.width * 0.45), dy1 + 6, int(dev.width * 0.55), dy1 + int(dev.height * 0.015))
    d_bg_d = dist(r_bg, d_bg)
    tot += 1
    tot_ok += 1 if d_bg_d <= 10 else 0
    L.append('   条下背景 稿 %s  真机 %s  Δ=%5.1f %s' % (h(r_bg), h(d_bg), d_bg_d, '✓' if d_bg_d <= 10 else ''))
    L.append('')
L.append('锚点级 Δ≤10 命中：%d/%d' % (tot_ok, tot))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:3200])
