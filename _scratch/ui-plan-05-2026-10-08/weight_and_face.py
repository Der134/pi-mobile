# -*- coding: utf-8 -*-
"""① Syne 400/700/800 与真机剪影对比（判定 Flutter 是否施加 wght 轴）
   ② 高度对齐的候选字体「0.18」+ 缩小「ms」与稿对比。"""
from PIL import Image, ImageDraw, ImageFont

FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"


def font(fn, w=None, size=64):
    f = ImageFont.truetype(FD + "\\" + fn, size)
    if w is not None and "VF" in fn:
        try:
            f.set_variation_by_axes([w])
        except Exception:
            pass
    return f


def draw(text, f, w=700, h=180, pad=8):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    ImageDraw.Draw(im).text((pad, pad), text, font=f, fill=(17, 17, 17))
    return im


def tight(im, th=140):
    g = im.convert("L")
    bb = Image.eval(g, lambda v: 255 - v).point(lambda v: 255 if v > 255 - th else 0).getbbox()
    return g.crop(bb)


# ① Syne 权重对比 vs 真机
dev = Image.open(DEV).convert("RGB")
dev_val = dev.crop((938, 182, 1330, 250))
rows = [("DEVICE 真机", dev_val.resize((dev_val.width, dev_val.height), Image.LANCZOS))]
for w in (400, 700, 800):
    t = tight(draw("0.56ms", font("Syne-VF.ttf", w, 100)))
    rows.append((f"Syne wght={w}", t))
H = sum(r[1].height + 26 for r in rows) + 10
W = max(r[1].width for r in rows) + 16
sheet = Image.new("RGB", (W, H), (235, 235, 235))
d = ImageDraw.Draw(sheet)
lab = ImageFont.truetype(FD + "\\NotoSansSC-Regular.otf", 15)
y = 6
for name, im in rows:
    d.text((8, y), name, font=lab, fill=(200, 0, 100))
    sheet.paste(im, (8, y + 20))
    y += im.height + 26
sheet.save(OUT + r"\syne_weight_cmp.png")

# ② 高度对齐的「0.18」+ 0.55「ms」候选 vs 稿
ren = Image.open(REN).convert("RGB")
ren_val = ren.crop((28, 28, 102, 54))
Z = 7
ren_big = ren_val.resize((ren_val.width * Z, ren_val.height * Z), Image.NEAREST)

CANDS = [("Inter-VF.ttf", 800), ("Inter-VF.ttf", 900), ("PlusJakartaSans-VF.ttf", 800),
         ("SpaceGrotesk-VF.ttf", 700), ("Manrope-VF.ttf", 800), ("NotoSansSC-Bold.otf", 700)]
rows2 = [("RENDER(稿)", ren_big)]
for fn, w in CANDS:
    size = 20
    f = font(fn, w, size)
    while f.getbbox("0")[3] - f.getbbox("0")[1] < 18 * Z and size < 200:
        size += 1
        f = font(fn, w, size)
    f2 = font(fn, w, int(size * 0.55))
    im = Image.new("RGB", (120 * Z, 26 * Z), (255, 255, 255))
    dd = ImageDraw.Draw(im)
    dd.text((6, 3 * Z), "0.18", font=f, fill=(17, 17, 17))
    wnum = f.getlength("0.18")
    dd.text((6 + wnum + 2, 3 * Z), "ms", font=f2, fill=(17, 17, 17))
    rows2.append((f"{fn} w={w} size={size}", im))
H2 = sum(r[1].height + 26 for r in rows2) + 10
W2 = max(r[1].width for r in rows2) + 16
sheet2 = Image.new("RGB", (W2, H2), (235, 235, 235))
d2 = ImageDraw.Draw(sheet2)
y = 6
for name, im in rows2:
    d2.text((8, y), name, font=lab, fill=(200, 0, 100))
    sheet2.paste(im, (8, y + 20))
    y += im.height + 26
sheet2.save(OUT + r"\numface_cmp.png")
print("saved", sheet.size, sheet2.size)
