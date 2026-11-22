# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"

f = ImageFont.truetype(FD + r"\Inter-VF.ttf", 60)
print("Inter axes:", f.get_variation_axes())
for w in (100, 400, 700, 800, 900):
    f2 = ImageFont.truetype(FD + r"\Inter-VF.ttf", 60)
    f2.set_variation_by_axes([w])
    im = Image.new("L", (400, 120), 255)
    ImageDraw.Draw(im).text((10, 20), "0.56ms", font=f2, fill=0)
    dark = sum(1 for p in im.getdata() if p < 128)
    print(f"  wght={w}: dark_px={dark}")

rows = []
for w in (100, 400, 700, 800, 900):
    f2 = ImageFont.truetype(FD + r"\Inter-VF.ttf", 60)
    f2.set_variation_by_axes([w])
    im = Image.new("RGB", (420, 100), (255, 255, 255))
    ImageDraw.Draw(im).text((8, 12), "0.56", font=f2, fill=(0, 0, 0))
    rows.append((f"Inter wght={w}", im))
sheet = Image.new("RGB", (440, len(rows) * 108), (235, 235, 235))
d = ImageDraw.Draw(sheet)
lab = ImageFont.truetype(FD + r"\NotoSansSC-Regular.otf", 15)
for i, (n, im) in enumerate(rows):
    d.text((8, i * 108), n, font=lab, fill=(200, 0, 100))
    sheet.paste(im, (8, i * 108 + 20))
sheet.save(OUT + r"\inter_weights.png")
print("saved")
