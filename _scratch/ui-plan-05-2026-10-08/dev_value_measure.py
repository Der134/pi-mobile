# -*- coding: utf-8 -*-
from PIL import Image
DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"


def blocks(px, x0, x1, y0, y1, th, minn):
    res, inb = [], False
    for y in range(y0, y1):
        n = sum(1 for x in range(x0, x1) if px[x, y] < th)
        if n >= minn and not inb:
            inb, ys = True, y
        elif n < minn and inb:
            inb = False
            res.append((ys, y - 1))
    if inb:
        res.append((ys, y1 - 1))
    return res


im = Image.open(DEV)
g = im.convert("L"); px = g.load()
for (a, b) in blocks(px, 700, 1600, 80, 400, 60, 4):
    cols = [x for x in range(700, 1600) if any(px[x, y] < 60 for y in range(a, b + 1))]
    if not cols:
        continue
    runs, s, prev = [], cols[0], cols[0]
    for x in cols[1:]:
        if x - prev > 2:
            runs.append((s, prev)); s = x
        prev = x
    runs.append((s, prev))
    print(f"BLOCK y={a}..{b} h={b-a+1} x={cols[0]}..{cols[-1]} w={cols[-1]-cols[0]+1} "
          f"w/h={(cols[-1]-cols[0]+1)/(b-a+1):.3f}")
    for i, (u, v) in enumerate(runs):
        print(f"   g#{i} x={u}..{v} w={v-u+1} w/h={(v-u+1)/(b-a+1):.3f}")

c = im.crop((880, 120, 1420, 320))
c.resize((c.width * 3, c.height * 3), Image.LANCZOS).save(OUT + r"\dev_value_zoom3.png")
print("saved")
