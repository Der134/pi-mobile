# -*- coding: utf-8 -*-
"""用本地字体资产复现「稿 vs 真机」的巨型值字形，判定真机字体族。"""
from PIL import Image, ImageDraw, ImageFont

FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"

tests = [
    ("Syne-VF.ttf", 800, "wght"),
    ("Inter-VF.ttf", 800, "wght"),
    ("SpaceGrotesk-VF.ttf", 700, "wght"),
    ("Manrope-VF.ttf", 800, "wght"),
    ("Outfit-VF.ttf", 800, "wght"),
    ("PlusJakartaSans-VF.ttf", 800, "wght"),
]

imgs = []
for fn, w, axis in tests:
    try:
        f = ImageFont.truetype(FD + "\\" + fn, 64)
        try:
            f.set_variation_by_axes([w])
        except Exception as e:
            print("var fail", fn, e)
        im = Image.new("RGB", (520, 100), (255, 255, 255))
        d = ImageDraw.Draw(im)
        d.text((10, 10), "0.56ms", font=f, fill=(17, 17, 17))
        d.text((10, 78), fn + f"  w={w}", font=ImageFont.truetype(FD + "\\NotoSansSC-Regular.otf", 14), fill=(120, 120, 120))
        imgs.append(im)
        print("ok", fn, w)
    except Exception as e:
        print("ERR", fn, e)

# 真机剪影
dev = Image.open(DEV).convert("RGB")
dev_crop = dev.crop((470, 500, 1290, 760)).resize((int(820 * 0.75), int(260 * 0.75)), Image.LANCZOS)
# 稿剪影
ren = Image.open(REN).convert("RGB")
ren_crop = ren.crop((20, 20, 200, 80))
ren_crop = ren_crop.resize((ren_crop.width * 3, ren_crop.height * 3), Image.LANCZOS)

W = 700
rows = imgs + [ren_crop, dev_crop]
H = sum(i.height + 8 for i in rows) + 10
sheet = Image.new("RGB", (W, H), (240, 240, 240))
y = 5
for i in rows:
    sheet.paste(i, (5, y))
    y += i.height + 8
sheet.save(OUT + r"\font_compare_056.png")
print("saved", sheet.size)
