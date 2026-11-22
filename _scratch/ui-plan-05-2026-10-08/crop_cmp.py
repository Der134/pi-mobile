# -*- coding: utf-8 -*-
"""05 exaggerated：稿 vs 真机 巨型 RPC 值 裁剪 + 逐字形尺寸量化。
只读证据，不改 App。"""
import sys
from PIL import Image

DEV = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08\shot_00_now.png"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"

dev = Image.open(DEV).convert("RGB")
ren = Image.open(REN).convert("RGB")
print("dev", dev.size, "render", ren.size)


def bbox_ink(img, box, thresh=140):
    """返回 box 内暗像素的 tight bbox（相对 box 左上角）。"""
    sub = img.crop(box).convert("L")
    px = sub.load()
    w, h = sub.size
    minx, miny, maxx, maxy = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            if px[x, y] < thresh:
                if x < minx:
                    minx = x
                if y < miny:
                    miny = y
                if x > maxx:
                    maxx = x
                if y > maxy:
                    maxy = y
    if maxx < 0:
        return None
    return (minx, miny, maxx, maxy)


def glyph_runs(img, box, thresh=140, gap=2):
    """按列投影切出字形 run，返回 [(x0,x1,y0,y1)]。"""
    sub = img.crop(box).convert("L")
    px = sub.load()
    w, h = sub.size
    cols = []
    for x in range(w):
        dark = any(px[x, y] < thresh for y in range(h))
        cols.append(dark)
    runs = []
    x = 0
    while x < w:
        if cols[x]:
            x0 = x
            blank = 0
            x1 = x
            while x < w and blank <= gap:
                if cols[x]:
                    x1 = x
                    blank = 0
                else:
                    blank += 1
                x += 1
            y0, y1 = h, -1
            for xx in range(x0, x1 + 1):
                for y in range(h):
                    if px[xx, y] < thresh:
                        if y < y0:
                            y0 = y
                        if y > y1:
                            y1 = y
            runs.append((x0, x1, y0, y1))
        else:
            x += 1
    return runs


# 真机 3200x2136：巨型值区（左上白卡）
dev_box = (140, 150, 1500, 400)
ren_box = (10, 5, 400, 90)

for name, img, box in (("DEV", dev, dev_box), ("RENDER", ren, ren_box)):
    b = bbox_ink(img, box)
    print(f"\n== {name} box={box} ink_bbox={b}")
    if b:
        print(f"   ink w={b[2]-b[0]+1} h={b[3]-b[1]+1} aspect(w/h)={(b[2]-b[0]+1)/(b[3]-b[1]+1):.3f}")
    runs = glyph_runs(img, box)
    print(f"   {len(runs)} glyph-runs:")
    for i, (x0, x1, y0, y1) in enumerate(runs):
        gw, gh = x1 - x0 + 1, y1 - y0 + 1
        print(f"     #{i} w={gw:3d} h={gh:3d} aspect={gw/gh:.3f}")

# 拼图：稿在上、真机在下，均放大到同一展示高度
crop_d = dev.crop(dev_box)
crop_r = ren.crop(ren_box)
scale = 3
crop_d = crop_d.resize((crop_d.width * 2, crop_d.height * 2), Image.LANCZOS)
crop_r = crop_r.resize((int(crop_r.width * scale), int(crop_r.height * scale)), Image.LANCZOS)
W = max(crop_d.width, crop_r.width)
H = crop_d.height + crop_r.height + 30
sheet = Image.new("RGB", (W, H), (255, 0, 255))
sheet.paste(crop_r, (0, 0))
sheet.paste(crop_d, (0, crop_r.height + 30))
sheet.save(OUT + r"\cmp_value_zoom.png")
print("\nsaved cmp_value_zoom.png", sheet.size)
