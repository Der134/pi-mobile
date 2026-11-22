# -*- coding: utf-8 -*-
"""判定 Flutter 是否把 fontWeight 映射到 wght 轴：用真机 ink 宽度反查 Syne 400/800。"""
from PIL import Image, ImageDraw, ImageFont
FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"

print("Syne axes:", ImageFont.truetype(FD + r"\Syne-VF.ttf", 40).get_variation_axes())
print("Inter axes:", ImageFont.truetype(FD + r"\Inter-VF.ttf", 40).get_variation_axes())
print("Manrope axes:", ImageFont.truetype(FD + r"\Manrope-VF.ttf", 40).get_variation_axes())


def w_of(fn, axes, text, px):
    f = ImageFont.truetype(FD + "\\" + fn, px)
    try:
        f.set_variation_by_axes(axes)
    except Exception as e:
        print("  var err", e)
    im = Image.new("L", (1200, 300), 255)
    ImageDraw.Draw(im).text((20, 40), text, font=f, fill=0)
    bb = Image.eval(im, lambda v: 255 - v).getbbox()
    return bb[2] - bb[0], bb[3] - bb[1]


print("\n字号 65px（=26dp × DPR2.5）：`0.56` 的 ink 宽×高")
for axes, tag in [([400], "Syne wght400"), ([800], "Syne wght800")]:
    w, h = w_of("Syne-VF.ttf", axes, "0.56", 65)
    print(f"  {tag:14s} w={w} h={h}")
print("  真机实测       w=219 h=53  ← 与哪个匹配？")

print("\nInter（注意：轴序 = Optical size, Weight）")
for axes, tag in [([32, 400], "Inter opsz32/w400"), ([32, 800], "Inter opsz32/w800"),
                  ([14, 800], "Inter opsz14/w800")]:
    w, h = w_of("Inter-VF.ttf", axes, "0.56", 65)
    wm, hm = w_of("Inter-VF.ttf", axes, "0.18", 65)
    print(f"  {tag:18s} `0.56` w={w} h={h}  ratio={w/h:.2f}")
print("\n稿（DPR2.5 换算）: `0.18` 应为 w=117.5 h=45 ratio=2.61")
