# -*- coding: utf-8 -*-
"""修复后（v1.1.59）真机巨型值定量 + 与稿/改前并排。"""
from PIL import Image, ImageDraw, ImageFont

OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
DEV2 = OUT + r"\shot_01_v1159_engine.png"
DEV1 = OUT + r"\shot_00_now.png"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"


def runs(im, box, th=110, gap=3):
    g = im.convert("L")
    px = g.load()
    x0, y0, x1, y1 = box
    cols = [x for x in range(x0, x1) if any(px[x, y] < th for y in range(y0, y1))]
    if not cols:
        return []
    out, s, prev = [], cols[0], cols[0]
    for x in cols[1:]:
        if x - prev > gap:
            out.append((s, prev)); s = x
        prev = x
    out.append((s, prev))
    res = []
    for (a, b) in out:
        ys = [y for y in range(y0, y1) if any(px[x, y] < th for x in range(a, b + 1))]
        res.append((a, b, ys[0], ys[-1], b - a + 1, ys[-1] - ys[0] + 1))
    return res


im2 = Image.open(DEV2)
im1 = Image.open(DEV1)
print("== v1.1.59 真机 遥测卡 ==")
for r in runs(im2, (2480, 1230, 3140, 1420)):
    a, b, ya, yb, w, h = r
    print(f"  x={a}..{b} w={w:3d} y={ya}..{yb} h={h:3d}  w/h={w/h:.3f}")

print("\n== v1.1.58 真机（改前）==")
for r in runs(im1, (900, 150, 1400, 300)):
    a, b, ya, yb, w, h = r
    print(f"  x={a}..{b} w={w:3d} y={ya}..{yb} h={h:3d}  w/h={w/h:.3f}")

print("\n== 稿（1 稿像素 = 1dp；DPR 2.5 ⇒ ×2.5 后与真机同尺度）==")
for r in runs(Image.open(REN), (25, 28, 105, 55), th=140, gap=2):
    a, b, ya, yb, w, h = r
    print(f"  x={a}..{b} w={w:3d} y={ya}..{yb} h={h:3d}  w/h={w/h:.3f}   "
          f"→ ×2.5: w={w*2.5:.0f} h={h*2.5:.0f}")

# 并排图：稿 ×2.5 / 改前 / 改后
card_ren = Image.open(REN).convert("RGB").crop((20, 25, 340, 93)).resize((800, 170), Image.LANCZOS)
card_pre = im1.convert("RGB").crop((900, 130, 1700, 300))
card_post = im2.convert("RGB").crop((2410, 1230, 3210, 1400))
sheet = Image.new("RGB", (820, 3 * 180 + 40), (238, 238, 238))
lab = ImageFont.truetype(FD + r"\NotoSansSC-Regular.otf", 17)
d = ImageDraw.Draw(sheet)
for i, (name, im) in enumerate([("RENDER 稿 x2.5", card_ren), ("DEVICE v1.1.58（改前）", card_pre),
                                ("DEVICE v1.1.59（改后）", card_post)]):
    y = 10 + i * 180
    d.text((10, y), name, font=lab, fill=(190, 0, 90))
    sheet.paste(im, (10, y + 20))
sheet.save(OUT + r"\verify_triple.png")
print("\nsaved verify_triple.png")
