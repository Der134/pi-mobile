# -*- coding: utf-8 -*-
"""PR4：按色定位卡上缘，比较「边缘上方光晕」范围（真机 vs 稿）。
定位法：在给定 x 上从上往下找第一个「明显偏青」的像素（g,b 明显高于 r 且亮度跳变）作为卡上缘。"""
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

dev = Image.open(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13_aurora_4pane.png').convert('RGB')
ren = p3_to_srgb(r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\aurora_tablet_wide_4pane.png').convert('RGB')


def h(c):
    return '#%02X%02X%02X' % c


def find_edge(im, x, y0, y1):
    """自上而下找青度（(g+b)/2 - r）最大跳变处。"""
    best, by = -1, None
    for y in range(y0, y1):
        r, g, b = im.getpixel((x, y))
        teal = (g + b) / 2.0 - r
        if teal > best:
            best, by = teal, y
    return by, best


def halo(im, x, edge_y, up=26):
    """打印卡上缘上方 up 像素的色带。"""
    out = []
    for y in range(edge_y - up, edge_y + 2, 2):
        out.append('%4d %s' % (y, h(im.getpixel((x, y)))))
    return out


for label, im, x, rng in [
    ('稿 会话卡1', ren, 200, (95, 130)),
    ('真机 会话卡1（x=500）', dev, 500, (250, 320)),
    ('真机 会话卡1（x=300）', dev, 300, (250, 320)),
    ('稿 引擎首卡', ren, 1120, (45, 85)),
    ('真机 引擎首卡(x=2800)', dev, 2800, (100, 200)),
]:
    y, sc = find_edge(im, x, rng[0], rng[1])
    print('\n%s：上缘定位 y=%s（青度=%.1f）' % (label, y, sc))
    if y is not None:
        for row in halo(im, x, y):
            print('   ', row)
