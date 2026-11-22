# -*- coding: utf-8 -*-
from PIL import Image
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
im = Image.open(REN).convert("RGB")
c = im.crop((0, 0, 460, 180))
c.resize((c.width * 4, c.height * 4), Image.LANCZOS).save(OUT + r"\render_head_zoom.png")
# 逐行暗像素数（找边框/文字行）
g = im.convert("L")
px = g.load()
print("row  darkcount(x<460)")
for y in range(0, 180):
    n = sum(1 for x in range(0, 460) if px[x, y] < 140)
    if n:
        print(f"  y={y:3d} n={n}")
