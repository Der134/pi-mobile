# -*- coding: utf-8 -*-
"""逐字形比对标定：稿的数字（0/1/8）宽高比 vs 各候选字体。"""
from PIL import Image, ImageDraw, ImageFont

FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"


def glyph_ratios(fn, w):
    f = ImageFont.truetype(FD + "\\" + fn, 200)
    if "VF" in fn:
        try:
            f.set_variation_by_axes([w])
        except Exception:
            pass
    out = {}
    for ch in "018ms":
        im = Image.new("L", (400, 400), 255)
        ImageDraw.Draw(im).text((40, 40), ch, font=f, fill=0)
        bb = Image.eval(im, lambda v: 255 - v).getbbox()
        gw, gh = bb[2] - bb[0], bb[3] - bb[1]
        out[ch] = (gw, gh, gw / gh)
    return out


# 稿：0=13x18, 1=11x18, 8=12x18, m=??x7, s=??x7
ren = Image.open(REN).convert("L")
px = ren.load()
print("稿 RENDER 逐字形（阈值 120）：")
for name, (x0, x1) in [("0", (32, 44)), ("1", (54, 64)), ("8", (67, 78)), ("ms", (80, 95))]:
    ys = [y for y in range(25, 70) if any(px[x, y] < 120 for x in range(x0, x1 + 1))]
    h = ys[-1] - ys[0] + 1 if ys else 0
    print(f"   {name:3s} w={x1-x0+1:3d} h={h:2d}  w/h={(x1-x0+1)/h:.3f}")

print("\n候选（100 或 200px 渲染，比例与字号无关）：")
TARGET = {0: 0.72, 1: 0.61, 8: 0.67}
for fn, w in [("Syne-VF.ttf", 800), ("Inter-VF.ttf", 800), ("Inter-VF.ttf", 900),
              ("SpaceGrotesk-VF.ttf", 700), ("PlusJakartaSans-VF.ttf", 800),
              ("Manrope-VF.ttf", 800), ("Outfit-VF.ttf", 800), ("NotoSansSC-Bold.otf", 700)]:
    r = glyph_ratios(fn, w)
    err = sum(abs(int(c) - TARGET[int(c)]) if c.isdigit() else 0 for c in "018")
    print(f"  {fn:26s} w={w:3d}  " +
          "  ".join(f"'{c}'={r[c][2]:.3f}" for c in "018") +
          f"   Δ={err:.3f}  'm'={r['m'][2]:.3f} 's'={r['s'][2]:.3f}")
