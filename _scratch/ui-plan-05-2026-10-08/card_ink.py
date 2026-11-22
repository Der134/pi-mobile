# -*- coding: utf-8 -*-
from PIL import Image

OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
im = Image.open(OUT + r"\shot_01_v1159_engine.png").convert("L")
px = im.load()
X0, Y0, X1, Y1 = 2500, 1228, 3000, 1340   # 卡片内部


def col_has_dark(x, th=110):
    return any(px[x, y] < th for y in range(Y0, Y1))


cols = [x for x in range(X0, X1) if col_has_dark(x)]
runs, s, prev = [], cols[0], cols[0]
for x in cols[1:]:
    if x - prev > 3:
        runs.append((s, prev)); s = x
    prev = x
runs.append((s, prev))
print("卡片内部字形 run（阈值 110）:")
for i, (a, b) in enumerate(runs):
    ys = [y for y in range(Y0, Y1) if any(px[x, y] < 110 for x in range(a, b + 1))]
    w, h = b - a + 1, ys[-1] - ys[0] + 1
    print(f"  #{i} x={a}..{b} w={w:3d} y={ys[0]}..{ys[-1]} h={h:3d} w/h={w/h:.3f}")
