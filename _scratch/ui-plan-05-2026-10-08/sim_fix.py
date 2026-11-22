# -*- coding: utf-8 -*-
"""05 巨型 RPC 值修复的**离屏仿真**：在真机截图的白卡上贴出 Inter 版数值，
   与「稿」和「真机现状」三方并排；并给出三者的定量宽高比。

真机 DPR=2.5 且逻辑视口 1280x854 == 设计稿 canvas ⇒ 稿的像素数可直接当 dp 读。
"""
from PIL import Image, ImageDraw, ImageFont

FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"

DPR = 2.5
SIZE = 26.0            # 现行 dp 字号（保持不变）
UNIT_K = 0.54          # 稿：单位 x 高 7dp / 数字高 18dp = 0.389 ⇒ k = 0.389*0.727/0.525 ≈ 0.54


def inter(w, px):
    f = ImageFont.truetype(FD + r"\Inter-VF.ttf", round(px))
    try:
        f.set_variation_by_axes([w])
    except Exception:
        pass
    return f


def ink(g, x0, y0, x1, y1, th=140):
    px = g.load()
    minx, miny, maxx, maxy = x1, y1, x0, y0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y] < th:
                minx = min(minx, x); maxx = max(maxx, x)
                miny = min(miny, y); maxy = max(maxy, y)
    if maxx < minx:
        return None
    return (minx, miny, maxx, maxy)


dev = Image.open(DEV).convert("RGB")
g = dev.convert("L")

# 真机现状定量
b_num = ink(g, 940, 180, 1165, 250)
b_unit = ink(g, 1166, 180, 1330, 250)
print(f"真机现状 数字 ink {b_num}  w={b_num[2]-b_num[0]+1} h={b_num[3]-b_num[1]+1} "
      f"ratio={(b_num[2]-b_num[0]+1)/(b_num[3]-b_num[1]+1):.2f}")
print(f"真机现状 单位 ink {b_unit}  w={b_unit[2]-b_unit[0]+1} h={b_unit[3]-b_unit[1]+1}")

# 稿定量
ren = Image.open(REN).convert("L")
b_rn = ink(ren, 28, 28, 79, 55)
b_ru = ink(ren, 79, 28, 100, 55)
print(f"稿      数字 ink {b_rn}  w={b_rn[2]-b_rn[0]+1} h={b_rn[3]-b_rn[1]+1} "
      f"ratio={(b_rn[2]-b_rn[0]+1)/(b_rn[3]-b_rn[1]+1):.2f}")
print(f"稿      单位 ink {b_ru}  w={b_ru[2]-b_ru[0]+1} h={b_ru[3]-b_ru[1]+1}")

# 仿真：把 Inter 版数值画到真机同一位置（先抹掉原值）
sim = dev.copy()
d = ImageDraw.Draw(sim)
d.rectangle([905, 150, 1600, 280], fill=(255, 255, 255))
fnum = inter(800, SIZE * DPR)
funit = inter(700, SIZE * UNIT_K * DPR)
x0, ybase = 945, 190
gnum = Image.new("L", (1600, 400), 255)
ImageDraw.Draw(gnum).text((0, 0), "0.56", font=fnum, fill=0)
bbox = Image.eval(gnum, lambda v: 255 - v).getbbox()
gnum_t = gnum.crop((bbox[0], max(0, bbox[1] - 40), bbox[2], bbox[3] + 40))
sim.paste(Image.new("L", gnum_t.size, 0).point(lambda v: 0), (0, 0))  # noop
d.text((x0, ybase), "0.56", font=fnum, fill=(10, 10, 10))
wnum = fnum.getlength("0.56")
d.text((x0 + wnum + 1, ybase + (fnum.size - funit.size) * 0.0), "ms", font=funit, fill=(10, 10, 10))

sim_g = sim.convert("L")
b_sn = ink(sim_g, 905, 150, 1600, 280)
print(f"\n仿真 Inter800 26dp + 单位x0.54：ink {b_sn} w={b_sn[2]-b_sn[0]+1} h={b_sn[3]-b_sn[1]+1}")
sim.save(OUT + r"\sim_fixed_full.png")

# 三方并排（同一比例：稿放大 2.5x 到真机像素尺度）
card_dev = dev.crop((900, 130, 1700, 300))
card_sim = sim.crop((900, 130, 1700, 300))
card_ren = ren.crop((20, 25, 340, 93)).resize((800, 170), Image.LANCZOS)
sheet = Image.new("RGB", (820, 3 * 180 + 40), (240, 240, 240))
lab = ImageFont.truetype(FD + r"\NotoSansSC-Regular.otf", 17)
dd = ImageDraw.Draw(sheet)
for i, (name, im) in enumerate([("RENDER 稿 (x2.5)", card_ren), ("DEVICE 现状 v1.1.58", card_dev),
                                ("SIM 修复后 Inter800+0.54ms", card_sim)]):
    y = 10 + i * 180
    dd.text((10, y), name, font=lab, fill=(190, 0, 90))
    sheet.paste(im, (10, y + 20))
sheet.save(OUT + r"\sim_triple.png")
print("saved sim_triple.png", sheet.size)
