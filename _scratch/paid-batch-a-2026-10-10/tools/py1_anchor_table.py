# -*- coding: utf-8 -*-
"""PY1：A13 元素锚点表 —— 按**结构**在两图里各自切出同一元素，再逐元素比色（Δ≤10 判据）。

锚点（两图同序定位，不靠"最显著色块"）：
 ① 遥测条三格：在条带内按 x 扫描切「同色段」（换色跳变 > 阈值）⇒ 按左→右顺序配对 1↔1、2↔2、3↔3；
 ② 左侧导航栏（rail）：最左 2% 列的中位数色；
 ③ 页面底/画布：条带与首卡之间的空白带中位数色；
 ④ 首卡内部：条带下方 6% 高度处的中位数色。
"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\py1.txt'
THEMES = ['bento', 'flat', 'dimensional', 'neubrutalism', 'skeuomorphic', 'memphis', 'vaporwave', 'aurora']


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def med(im, x0, y0, x1, y1, step=3):
    cols = []
    for y in range(max(0, y0), min(im.height, y1), step):
        for x in range(max(0, x0), min(im.width, x1), step):
            cols.append(im.getpixel((x, y)))
    if not cols:
        return None
    return tuple(int(sorted(c[i] for c in cols)[len(cols) // 2]) for i in range(3))


def band_y(im):
    """遥测条所在 y 带：取顶部 4%~11% 高度。"""
    return int(im.height * 0.04), int(im.height * 0.11)


def segment_cells(im, y0, y1, jump=40, min_w_frac=0.03):
    """横向按颜色跳变切段（>jump 视为换格），返回 [(x0,x1,median)]，按左→右顺序。"""
    w = im.width
    cells = []
    start = 0
    prev = None
    for x in range(0, w, 2):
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


L = ['=== PY1 A13 元素锚点表（结构配对；Δ≤10 判据）===', '']
for tid in THEMES:
    rend = os.path.join(REN, '%s_tablet_wide_engine.png' % tid)
    shot = os.path.join(SHOTS, 'a13g_%s_engine.png' % tid)
    if not (os.path.exists(rend) and os.path.exists(shot)):
        L.append('%-13s 缺图' % tid)
        continue
    ren = p3_to_srgb(rend).convert('RGB')
    dev = Image.open(shot).convert('RGB')
    L.append('--- %s（稿 %s / 真机 %s）---' % (tid, ren.size, dev.size))

    # ① 遥测条三格：各自切段后按顺序配对
    ry0, ry1 = band_y(ren)
    dy0, dy1 = band_y(dev)
    rc = segment_cells(ren, ry0, ry1)
    dc = segment_cells(dev, dy0, dy1)
    L.append('   稿格数 %d / 真机格数 %d' % (len(rc), len(dc)))
    for i in range(min(3, len(rc), len(dc))):
        d = dist(rc[i][2], dc[i][2])
        L.append('   ① 遥测第%d格  稿 %s(w=%d,%d%%)  真机 %s(w=%d,%d%%)  Δ=%5.1f %s' % (
            i + 1, h(rc[i][2]), rc[i][1] - rc[i][0], round(100 * (rc[i][1] - rc[i][0]) / ren.width),
            h(dc[i][2]), dc[i][1] - dc[i][0], round(100 * (dc[i][1] - dc[i][0]) / dev.width),
            d, '✓' if d <= 10 else ''))

    # ② rail（最左 2%）
    r_rail = med(ren, 0, int(ren.height * 0.30), int(ren.width * 0.02), int(ren.height * 0.70))
    d_rail = med(dev, 0, int(dev.height * 0.30), int(dev.width * 0.02), int(dev.height * 0.70))
    L.append('   ② rail        稿 %s  真机 %s  Δ=%5.1f %s' % (h(r_rail), h(d_rail), dist(r_rail, d_rail),
                                                          '✓' if dist(r_rail, d_rail) <= 10 else ''))
    # ③ 条带下方空隙（画布/页背景）
    r_bg = med(ren, int(ren.width * 0.45), ry1 + 4, int(ren.width * 0.55), ry1 + int(ren.height * 0.02))
    d_bg = med(dev, int(dev.width * 0.45), dy1 + 8, int(dev.width * 0.55), dy1 + int(dev.height * 0.02))
    L.append('   ③ 页背景       稿 %s  真机 %s  Δ=%5.1f %s' % (h(r_bg), h(d_bg), dist(r_bg, d_bg),
                                                          '✓' if dist(r_bg, d_bg) <= 10 else ''))
    # ④ 首卡内部
    r_card = med(ren, int(ren.width * 0.4), ry1 + int(ren.height * 0.03), int(ren.width * 0.6), ry1 + int(ren.height * 0.05))
    d_card = med(dev, int(dev.width * 0.4), dy1 + int(dev.height * 0.03), int(dev.width * 0.6), dy1 + int(dev.height * 0.05))
    L.append('   ④ 首卡面       稿 %s  真机 %s  Δ=%5.1f %s' % (h(r_card), h(d_card), dist(r_card, d_card),
                                                          '✓' if dist(r_card, d_card) <= 10 else ''))
    L.append('')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:3000])
