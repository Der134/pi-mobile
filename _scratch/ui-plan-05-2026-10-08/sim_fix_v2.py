# -*- coding: utf-8 -*-
"""最终参数标定 + 修正后的仿真（Inter 轴序 = Optical size, Weight）。"""
from PIL import Image, ImageDraw, ImageFont

FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
DPR, SIZE = 2.5, 26.0


def inter(opsz, wght, px):
    f = ImageFont.truetype(FD + r"\Inter-VF.ttf", round(px))
    f.set_variation_by_axes([opsz, wght])
    return f


def ink_h(f, ch):
    im = Image.new("L", (600, 400), 255)
    ImageDraw.Draw(im).text((40, 40), ch, font=f, fill=0)
    bb = Image.eval(im, lambda v: 255 - v).getbbox()
    return bb[3] - bb[1], bb[2] - bb[0]


for opsz in (14, 32):
    for wght in (400, 700, 800):
        f = inter(opsz, wght, 200)
        h0, w0 = ink_h(f, "0")
        hm, wm = ink_h(f, "m")
        k = 0.389 * h0 / hm          # 稿：单位 x 高 / 数字高 = 7/18 = 0.389
        print(f"Inter opsz={opsz:2d} wght={wght}: '0' {w0}x{h0} (h/size={h0/200:.3f})  "
              f"'m' {wm}x{hm} (h/size={hm/200:.3f})  ⇒ 单位字号系数 k={k:.3f}")

OPSZ, WGHT, K = 14, 800, 0.55
fnum = inter(OPSZ, WGHT, SIZE * DPR)
funit = inter(OPSZ, WGHT, SIZE * K * DPR)
print(f"\n采用 opsz={OPSZ} wght={WGHT} 单位系数 k={K}")

dev = Image.open(DEV).convert("RGB")
sim = dev.copy()
d = ImageDraw.Draw(sim)
d.rectangle([905, 145, 1700, 285], fill=(255, 255, 255))
d.text((945, 185), "0.56", font=fnum, fill=(10, 10, 10))
wnum = fnum.getlength("0.56")
d.text((945 + wnum - 3, 185), "ms", font=funit, fill=(10, 10, 10))
sim.save(OUT + r"\sim_fixed_v2.png")


def ink(g, box, th=140):
    px = g.load()
    x0, y0, x1, y1 = box
    minx, miny, maxx, maxy = x1, y1, x0, y0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y] < th:
                minx = min(minx, x); maxx = max(maxx, x)
                miny = min(miny, y); maxy = max(maxy, y)
    return (minx, miny, maxx, maxy)


sg = sim.convert("L")
bn = ink(sg, (940, 150, 940 + int(wnum) + 1, 285))
bu = ink(sg, (940 + int(wnum) - 4, 150, 1700, 285))
print(f"仿真数字 ink {bn} w={bn[2]-bn[0]+1} h={bn[3]-bn[1]+1} ratio={(bn[2]-bn[0]+1)/(bn[3]-bn[1]+1):.2f}")
print(f"仿真单位 ink {bu} w={bu[2]-bu[0]+1} h={bu[3]-bu[1]+1}")

ren = Image.open(REN).convert("RGB")
card_dev = dev.crop((900, 130, 1700, 300))
card_sim = sim.crop((900, 130, 1700, 300))
card_ren = ren.crop((20, 25, 340, 93)).resize((800, 170), Image.LANCZOS)
sheet = Image.new("RGB", (820, 3 * 180 + 40), (238, 238, 238))
lab = ImageFont.truetype(FD + r"\NotoSansSC-Regular.otf", 17)
dd = ImageDraw.Draw(sheet)
for i, (name, im) in enumerate([("RENDER 稿 x2.5", card_ren), ("DEVICE 现状 v1.1.58", card_dev),
                                (f"SIM Inter opsz{OPSZ}/w{WGHT} + 单位x{K}", card_sim)]):
    y = 10 + i * 180
    dd.text((10, y), name, font=lab, fill=(190, 0, 90))
    sheet.paste(im, (10, y + 20))
sheet.save(OUT + r"\sim_triple_v2.png")
print("saved sim_triple_v2.png")
