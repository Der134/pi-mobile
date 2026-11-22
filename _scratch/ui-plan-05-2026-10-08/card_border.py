# -*- coding: utf-8 -*-
"""精测 v1.1.59 巨型值：先定位卡片边框，再量内部文字 ink。"""
from PIL import Image

OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
im = Image.open(OUT + r"\shot_01_v1159_engine.png").convert("L")
px = im.load()
# 找卡片上下边框（长横线）
print("长横线（y: 暗像素数>500, x∈[2400,3180]）:")
for y in range(1180, 1460):
    n = sum(1 for x in range(2400, 3180) if px[x, y] < 110)
    if n > 500:
        print(f"   y={y} n={n}")
print("长竖线（x: 暗像素数>100, y∈[1180,1460]）:")
for x in range(2380, 3220):
    n = sum(1 for y in range(1180, 1460) if px[x, y] < 110)
    if n > 100:
        print(f"   x={x} n={n}")
