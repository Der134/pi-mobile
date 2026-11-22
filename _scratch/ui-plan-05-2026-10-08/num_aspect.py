# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"

g = Image.open(REN).convert("L")
px = g.load()


def rows_of(x0, x1, y0=25, y1=70, th=120):
    rs = [y for y in range(y0, y1) if any(px[x, y] < th for x in range(x0, x1 + 1))]
    return (rs[0], rs[-1], rs[-1] - rs[0] + 1) if rs else None


print("稿 数字区 x32..78 :", rows_of(32, 78))
print("稿 单位区 x80..95 :", rows_of(80, 95))
print("稿 全串  x32..95 :", rows_of(32, 95))


def aspect(fn, w, text):
    f = ImageFont.truetype(FD + "\\" + fn, 100)
    if "VF" in fn:
        try:
            f.set_variation_by_axes([w])
        except Exception:
            pass
    im = Image.new("L", (900, 260), 255)
    ImageDraw.Draw(im).text((20, 40), text, font=f, fill=0)
    bb = im.getbbox()          # 非零区域
    ink = Image.eval(im, lambda v: 255 - v).getbbox()
    gw, gh = ink[2] - ink[0], ink[3] - ink[1]
    return gw, gh, gw / gh


print("\n'0.18' 宽高比（越大越宽=越扁）:")
for fn, w in [("Syne-VF.ttf", 800), ("Inter-VF.ttf", 800), ("Inter-VF.ttf", 900),
              ("NotoSansSC-Bold.otf", 700), ("SpaceGrotesk-VF.ttf", 700),
              ("Manrope-VF.ttf", 800), ("Outfit-VF.ttf", 800), ("PlusJakartaSans-VF.ttf", 800),
              ("JetBrainsMono-SemiBold.ttf", 600)]:
    gw, gh, r = aspect(fn, w, "0.18")
    gw2, gh2, r2 = aspect(fn, w, "ms")
    print(f"  {fn:26s} w={w:3d}  '0.18' {gw:4d}x{gh:3d} ratio={r:.2f}   'ms' {gw2:3d}x{gh2:3d} ratio={r2:.2f}")
print("\n稿参考： '0.18' 47x18 ratio=2.61 ； 'ms' 16x?? （上）")
