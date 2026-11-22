# -*- coding: utf-8 -*-
from PIL import Image
DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
im = Image.open(DEV)
c = im.crop((240, 440, 1400, 800))
c.save(OUT + r"\dev_value_region.png")
print(c.size)
g = im.convert("L")
px = g.load()
# 在区域内找“行块”并把每块的列范围也给出（阈值 100，避开灰色小字）
blocks = []
inb = False
for y in range(440, 800):
    n = sum(1 for x in range(240, 1400) if px[x, y] < 100)
    if n > 5 and not inb:
        inb = True; y0 = y
    elif n <= 5 and inb:
        inb = False
        blocks.append((y0, y - 1))
if inb:
    blocks.append((y0, 799))
for (a, b) in blocks:
    cols = [x for x in range(240, 1400) if any(px[x, y] < 100 for y in range(a, b + 1))]
    runs = []
    s = cols[0]; prev = cols[0]
    for x in cols[1:]:
        if x - prev > 3:
            runs.append((s, prev)); s = x
        prev = x
    runs.append((s, prev))
    print(f"block y={a}..{b} h={b-a+1} cols={cols[0]}..{cols[-1]} w={cols[-1]-cols[0]+1} "
          f"w/h={(cols[-1]-cols[0]+1)/(b-a+1):.3f} runs={[ (u,v,v-u+1) for u,v in runs ]}")
