# -*- coding: utf-8 -*-
"""把候选字体按「数字高度 = 稿的数字高度」等比渲染，与稿并排做形状比对。"""
from PIL import Image, ImageDraw, ImageFont

FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"

# 稿：`0.18ms` ink 在 x32..95, y32..49 → 高 18px
ren = Image.open(REN).convert("RGB")
ren_val = ren.crop((28, 28, 104, 54))  # 留白
zoom = 6
ren_big = ren_val.resize((ren_val.width * zoom, ren_val.height * zoom), Image.LANCZOS)

CANDS = [
    ("Syne-VF.ttf", 800, "Syne 800"),
    ("Inter-VF.ttf", 800, "Inter 800"),
    ("Inter-VF.ttf", 900, "Inter 900"),
    ("NotoSansSC-Bold.otf", 700, "NotoSansSC 700"),
    ("SpaceGrotesk-VF.ttf", 700, "SpaceGrotesk 700"),
    ("JetBrainsMono-SemiBold.ttf", 600, "JetBrainsMono 600"),
]

rows = [("RENDER(稿) 0.18ms", ren_big)]
for fn, w, label in CANDS:
    # 选一个 size 使 '0' 的数字高度 ≈ 18px（稿）= 18*zoom
    size = 40
    for _ in range(40):
        f = ImageFont.truetype(FD + "\\" + fn, size)
        if "VF" in fn:
            try:
                f.set_variation_by_axes([w])
            except Exception:
                pass
        bb = f.getbbox("0")
        if (bb[3] - bb[1]) >= 18 * zoom:
            break
        size += 1
    im = Image.new("RGB", (140 * zoom, 30 * zoom), (255, 255, 255))
    ImageDraw.Draw(im).text((6, 2 * zoom), "0.18ms", font=f, fill=(17, 17, 17))
    rows.append((f"{label} size={size}", im))

W = max(r[1].width for r in rows) + 20
H = sum(r[1].height + 34 for r in rows) + 10
sheet = Image.new("RGB", (W, H), (230, 230, 230))
d = ImageDraw.Draw(sheet)
lab = ImageFont.truetype(FD + "\\NotoSansSC-Regular.otf", 16)
y = 6
for name, im in rows:
    d.text((8, y), name, font=lab, fill=(200, 0, 100))
    sheet.paste(im, (8, y + 22))
    y += im.height + 34
sheet.save(OUT + r"\cand_compare.png")
print("saved", sheet.size)
