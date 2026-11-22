# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw
DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
im = Image.open(DEV)
g = im.convert("L")
px = g.load()
W, H = g.size
print("size", W, H)
# 全图扫：每行暗像素总数，找最大的文字行
best = []
for y in range(0, H, 2):
    n = sum(1 for x in range(0, W, 2) if px[x, y] < 90)
    best.append((n, y))
best.sort(reverse=True)
print("top dark rows:", best[:12])
# 带网格缩略图
th = im.copy()
d = ImageDraw.Draw(th)
for x in range(0, W, 200):
    d.line([(x, 0), (x, H)], fill=(255, 0, 0), width=2)
    d.text((x + 4, 6), str(x), fill=(255, 0, 0))
for y in range(0, H, 200):
    d.line([(0, y), (W, y)], fill=(0, 128, 255), width=2)
    d.text((6, y + 4), str(y), fill=(0, 128, 255))
th.resize((W // 2, H // 2), Image.LANCZOS).save(OUT + r"\dev_grid.png")
print("saved dev_grid.png")
