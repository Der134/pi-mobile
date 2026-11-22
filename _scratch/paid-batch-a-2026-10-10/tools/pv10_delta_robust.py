# -*- coding: utf-8 -*-
"""PV10（v1.2.28 终验·稳健版）：
① 背景取样改**中位数**（避开标签/分隔线）；② 增量向量 Δ 对稿；③ 主键绿晕：全栏扫绿键再量外侧。"""
import io
import sys
import time

import tp
import pi

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')
from PIL import Image
from p3cmp import p3_to_srgb  # noqa

OUT = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\pv10.txt'
REN = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders\aurora_tablet_wide_4pane.png'


def h(c):
    return '#%02X%02X%02X' % c


def vdist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def med(im, x, y0, y1):
    cols = [im.getpixel((xx, y)) for xx in range(x - 20, x + 21, 10) for y in range(y0, y1)]
    return tuple(int(sorted(c[i] for c in cols)[len(cols) // 2]) for i in range(3))


L = []
L.append('=== PV10 %s ===' % time.strftime('%Y-%m-%d %H:%M:%S'))
im = Image.open(r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\shots\a13v5_aurora_4pane.png').convert('RGB')
ren = p3_to_srgb(REN).convert('RGB')

best, by = -1e9, None
for y in range(330, 470):
    r, g, b = im.getpixel((500, y))
    t = (g + b) / 2 - r
    if t > best:
        best, by = t, y
L.append('设备会话卡上缘 y=%s（x=500）' % by)

dev_bg = med(im, 500, by - 70, by - 55)
dev_edge = im.getpixel((500, by - 1))
di = tuple(a - b for a, b in zip(dev_edge, dev_bg))
ren_bg = med(ren, 200, 60, 75)
ren_edge = ren.getpixel((200, 111))
ri = tuple(a - b for a, b in zip(ren_edge, ren_bg))
L.append('设备：背景(中位) %s → 边缘 %s；增量 %s' % (h(dev_bg), h(dev_edge), di))
L.append('稿  ：背景(中位) %s → 边缘 %s；增量 %s' % (h(ren_bg), h(ren_edge), ri))
L.append('增量向量 Δ = %.1f（判据 ≤10）%s' % (vdist(di, ri), '  ✓ PASS' if vdist(di, ri) <= 10 else '  ✗ FAIL'))

# 主键绿晕：在引擎栏区域内找绿填充块
gy = gx = None
for y in range(1200, 2100, 2):
    for x in range(2500, 3150, 6):
        r, g, b = im.getpixel((x, y))
        if g > 200 and r < 160 and b < 210:
            gy, gx = y, x
            break
    if gy:
        break
if gy:
    bg = med(im, gx, gy - 60, gy - 45)
    edge = im.getpixel((gx, gy - 1))
    L.append('主键：绿填充首见于 y=%s x=%s；外侧背景 %s → 贴边 %s；增量 %s' % (
        gy, gx, h(bg), h(edge), tuple(a - b for a, b in zip(edge, bg))))
else:
    L.append('主键：未在引擎栏找到绿色填充（可能本布局无该键）')
io.open(OUT, 'w', encoding='utf-8').write('\n'.join(L))
print('WROTE', OUT)
