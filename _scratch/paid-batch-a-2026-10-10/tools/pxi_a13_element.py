# -*- coding: utf-8 -*-
"""PXI：A13 逐元素复核（结构锚点）——
① 在稿里找缺失主色的**区域**（bbox + 占比）⇒ 判定它对应哪个元素（大块/小点）；
② 用**同相对位置**映射到真机（稿 1280×854 ↔ 真机 3200×2136，比例 2.5×），取 21×21 中位数比对 Δ。
"""
import io
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

SHOTS = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\shots'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pxi.txt'
SCALE = 2.5

CASES = [
    # (theme, 布局, 稿缺失色#RRGGBB, 说明)
    ('skeuomorphic', 'engine', '482810', '稿里占 39% 的大面积深棕（引擎布局）'),
    ('skeuomorphic', '4pane', '482810', '稿里占 15% 的深棕（四窗格）'),
    ('bento', 'engine', '0050D8', '稿里占 14% 的强蓝（引擎布局）'),
    ('neubrutalism', 'engine', 'F8D830', '稿里占 12% 的亮黄（引擎布局）'),
    ('flat', 'engine', '0088E8', '稿里占 9% 的蓝（引擎布局）'),
    ('dimensional', 'engine', '0060F0', '稿里占 7% 的蓝（引擎布局）'),
    ('vaporwave', 'engine', '000080', '稿里占 7% 的深蓝（引擎布局）'),
]


def h(c):
    return '#%02X%02X%02X' % c


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def bbox_of(im, rgb, tol=10):
    xs, ys, n = [], [], 0
    w, hh = im.size
    for y in range(0, hh, 2):
        for x in range(0, w, 2):
            if dist(im.getpixel((x, y)), rgb) <= tol:
                xs.append(x)
                ys.append(y)
                n += 1
    if not xs:
        return None
    return (min(xs), min(ys), max(xs), max(ys), n)


def dev_med(im, x, y, r=10):
    cols = [im.getpixel((xx, yy)) for xx in range(max(0, x - r), min(im.width, x + r))
            for yy in range(max(0, y - r), min(im.height, y + r))]
    return tuple(int(sorted(c[i] for c in cols)[len(cols) // 2]) for i in range(3))


L = ['=== PXI A13 逐元素复核（结构锚点：稿 bbox → 同相对位置映射真机）===',
     '%-13s %-7s %-6s %-22s %-9s %-9s %6s' % ('theme', '布局', '色', '稿区域 bbox(x0,y0,x1,y1)', '稿色', '真机色', 'Δ')]
for tid, layout, hexs, note in CASES:
    rend = os.path.join(REN, '%s_tablet_wide_%s.png' % (tid, '4pane' if layout == '4pane' else 'engine'))
    shot = os.path.join(SHOTS, 'a13f_%s_4pane.png' % tid if layout == '4pane' else 'a13g_%s_engine.png' % tid)
    if not (os.path.exists(rend) and os.path.exists(shot)):
        L.append('%-13s 缺图' % tid)
        continue
    ren = p3_to_srgb(rend).convert('RGB')
    dev = Image.open(shot).convert('RGB')
    rgb = tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))
    bb = bbox_of(ren, rgb)
    if bb is None:
        L.append('%-13s %-7s %-6s 稿里找不到该色' % (tid, layout, '#' + hexs))
        continue
    x0, y0, x1, y1, n = bb
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    dcx, dcy = int(cx * SCALE), int(cy * SCALE)
    dmed = dev_med(dev, dcx, dcy)
    d = dist(rgb, dmed)
    L.append('%-13s %-7s %-6s (%4d,%3d)-(%4d,%3d) %-9s %-9s %6.1f  %s' % (
        tid, layout, '#' + hexs, x0, y0, x1, y1, h(rgb), h(dmed), d,
        '✓≤10' if d <= 10 else ('区域可能不对齐' if d > 60 else '')))
    L.append('        ↳ %s；稿中心相对位置 (%.2f, %.2f)' % (note, cx / 1280.0, cy / 854.0))
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('\n'.join(L).encode('unicode_escape').decode('ascii')[:2600])
