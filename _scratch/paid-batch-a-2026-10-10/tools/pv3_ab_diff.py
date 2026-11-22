# -*- coding: utf-8 -*-
"""PV3：v1.2.24 与 v1.2.25 的 aurora 四窗格截图逐像素 A/B（找发光是否有变化、在哪些区域）。"""
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image, ImageChops  # noqa

A = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13_aurora_4pane.png'          # v1.2.24
B = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13v2_aurora_4pane.png'        # v1.2.25
a = Image.open(A).convert('RGB')
b = Image.open(B).convert('RGB')
print('sizes', a.size, b.size)
d = ImageChops.difference(a, b)
bbox = d.getbbox()
print('差异包围盒 =', bbox)

# 统计差异幅度
hist = d.convert('L').histogram()
tot = sum(hist)
big = sum(hist[8:])
print('像素总数 %d；差>8 的像素 %d（%.3f%%）' % (tot, big, 100.0 * big / tot))

# 卡缘区域（真机会话卡 1 上缘 y≈300、x 200..1100）逐行差异
for y in range(250, 320, 6):
    row = [d.getpixel((x, y)) for x in range(250, 1050, 100)]
    print('  y=%3d 行差异 %s' % (y, ['%d' % (max(p)) for p in row]))

# 主键区域（引擎栏底部绿键 y≈1640..1660）
for y in range(1630, 1680, 6):
    row = [d.getpixel((x, y)) for x in range(2500, 3200, 100)]
    print('  y=%4d 行差异(键区) %s' % (y, ['%d' % (max(p)) for p in row]))
