# -*- coding: utf-8 -*-
"""PV5：A/B 差异分区统计（8×6 网格）+ 亮线定位，判断发光变化落在哪个区域。"""
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image, ImageChops  # noqa

A = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13_aurora_4pane.png'
B = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13v2_aurora_4pane.png'
a = Image.open(A).convert('RGB')
b = Image.open(B).convert('RGB')
d = ImageChops.difference(a, b).convert('L')
W, H = d.size
cols, rows = 8, 6
print('差异 >6 的像素数（按 8×6 网格）')
hdr = '        ' + ' '.join('%7d' % int(W * (j + 1) / cols) for j in range(cols))
print(hdr)
for i in range(rows):
    y0, y1 = int(H * i / rows), int(H * (i + 1) / rows)
    cells = []
    for j in range(cols):
        x0, x1 = int(W * j / cols), int(W * (j + 1) / cols)
        n = 0
        for y in range(y0, y1, 3):
            for x in range(x0, x1, 3):
                if d.getpixel((x, y)) > 6:
                    n += 1
        cells.append(n)
    print('y%4d-%4d ' % (y0, y1) + ' '.join('%7d' % c for c in cells))

print('\n左栏（x 150..1150）纵向亮线/边界扫描（v1.2.25 图）：')
im = b
prev = None
for y in range(200, 700, 2):
    r, g, bl = im.getpixel((500, y))
    teal = (g + bl) / 2 - r
    if teal > 25:
        print('   y=%3d %s teal=%.0f' % (y, '#%02X%02X%02X' % (r, g, bl), teal))
