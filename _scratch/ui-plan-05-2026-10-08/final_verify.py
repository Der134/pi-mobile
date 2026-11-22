# -*- coding: utf-8 -*-
"""同一页面（设置页 / 宽卡 26dp 分支）改前 vs 改后 + 稿 三方定量与拼图。"""
from PIL import Image, ImageDraw, ImageFont

OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
PRE, POST = OUT + r"\shot_00_now.png", OUT + r"\shot_03_v1159_settings.png"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"


def card_box(path):
    im = Image.open(path).convert("L")
    px = im.load()
    ys = [y for y in range(100, 400) if sum(1 for x in range(900, 3130) if px[x, y] < 110) > 1500]
    xs = [x for x in range(880, 1000) if sum(1 for y in range(ys[0], ys[-1]) if px[x, y] < 110) > 80]
    return im, ys[0], ys[-1], xs


def glyphs(im, x0, x1, y0, y1, th=110, gap=3):
    px = im.load()
    cols = [x for x in range(x0, x1) if any(px[x, y] < th for y in range(y0, y1))]
    runs, s, prev = [], cols[0], cols[0]
    for x in cols[1:]:
        if x - prev > gap:
            runs.append((s, prev)); s = x
        prev = x
    runs.append((s, prev))
    out = []
    for (a, b) in runs:
        yy = [y for y in range(y0, y1) if any(px[x, y] < th for x in range(a, b + 1))]
        out.append((a, b, b - a + 1, yy[0], yy[-1], yy[-1] - yy[0] + 1))
    return out


for tag, path in (("改前 v1.1.58", PRE), ("改后 v1.1.59", POST)):
    im, ytop, ybot, xs = card_box(path)
    print(f"\n== {tag}: 卡片边框 y={ytop}..{ybot} 左边框 x={xs[:3]} ==")
    for (a, b, w, ya, yb, h) in glyphs(im, xs[0] + 6, xs[0] + 420, ytop + 4, ybot - 3):
        print(f"   x={a}..{b} w={w:3d} h={h:3d} w/h={w/h:.3f}")

# 拼图：稿 ×2.5 / 改前 / 改后（同一卡片区域）
ren = Image.open(REN).convert("RGB")
dev_pre = Image.open(PRE).convert("RGB")
dev_post = Image.open(POST).convert("RGB")
sheet = Image.new("RGB", (900, 3 * 178 + 30), (238, 238, 238))
d = ImageDraw.Draw(sheet)
lab = ImageFont.truetype(FD + r"\NotoSansSC-Regular.otf", 17)
rows = [("RENDER 稿（×2.5 → 真机像素尺度）", ren.crop((20, 25, 380, 97)).resize((880, 176), Image.LANCZOS)),
        ("DEVICE v1.1.58 改前（Syne 800 整串）", dev_pre.crop((880, 120, 1780, 300))),
        ("DEVICE v1.1.59 改后（Inter 800 + 单位 0.53）", dev_post.crop((880, 120, 1780, 300)))]
for i, (name, im) in enumerate(rows):
    y = 6 + i * 178
    d.text((8, y), name, font=lab, fill=(190, 0, 90))
    sheet.paste(im, (8, y + 20))
sheet.save(OUT + r"\FINAL-before-after.png")
print("\nsaved FINAL-before-after.png")
