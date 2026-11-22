# -*- coding: utf-8 -*-
from PIL import Image

DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"


def profile(img, x0, x1, y0, y1, thresh=120, tag=""):
    g = img.convert("L")
    px = g.load()
    print(f"-- {tag} 行投影 x[{x0},{x1}) y[{y0},{y1}) thresh={thresh}")
    rows = []
    for y in range(y0, y1):
        n = sum(1 for x in range(x0, x1) if px[x, y] < thresh)
        if n:
            rows.append((y, n))
    if rows:
        print(f"   ink rows {rows[0][0]}..{rows[-1][0]}  (h={rows[-1][0]-rows[0][0]+1})")
        for y, n in rows:
            if n > 3:
                print(f"     y={y} n={n}")
    # 列投影（限定在文字行内）
    if rows:
        ya, yb = rows[0][0], rows[-1][0]
        cols = [x for x in range(x0, x1) if any(px[x, y] < thresh for y in range(ya, yb + 1))]
        if cols:
            print(f"   ink cols {cols[0]}..{cols[-1]} (w={cols[-1]-cols[0]+1})  w/h={(cols[-1]-cols[0]+1)/(yb-ya+1):.3f}")
            runs = []
            s = cols[0]; prev = cols[0]
            for x in cols[1:]:
                if x - prev > 1:
                    runs.append((s, prev)); s = x
                prev = x
            runs.append((s, prev))
            for i, (a, b) in enumerate(runs):
                print(f"     glyph#{i} x={a}..{b} w={b-a+1}")


dev = Image.open(DEV)
ren = Image.open(REN)
print("dev", dev.size, "ren", ren.size)
# 真机：白卡内部（避开左右边框）——先大范围找行
profile(dev, 500, 1250, 400, 900, tag="DEV 巨型值")
# 稿：正文行（边框在 y=20；文字在 32..49）
profile(ren, 0, 400, 25, 70, tag="REN 巨型值")
