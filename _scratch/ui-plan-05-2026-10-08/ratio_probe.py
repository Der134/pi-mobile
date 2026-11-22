# -*- coding: utf-8 -*-
"""① 列出各 VF 的变体轴；② 用稿的字串 `0.18ms` 对比候选字体的 宽/高 比值。"""
from PIL import Image, ImageDraw, ImageFont
import os

FD = r"F:\workspace\pi-mobile\pipocket\app\assets\fonts"
OUT = r"F:\workspace\pi-mobile\_scratch\ui-plan-05-2026-10-08"
REN = r"F:\workspace\pi-mobile\UI-Design-Gemini\renders\exaggerated_tablet_wide_engine.png"

print("== 变体轴 ==")
for fn in sorted(os.listdir(FD)):
    if fn.lower().endswith((".ttf", ".otf")) and "VF" in fn:
        try:
            f = ImageFont.truetype(os.path.join(FD, fn), 40)
            print(f"  {fn:26s} axes={f.get_variation_names()}")
        except Exception as e:
            print(f"  {fn:26s} ERR {e}")


def ink_bbox(im, thresh=140):
    g = im.convert("L")
    px = g.load()
    w, h = g.size
    minx, miny, maxx, maxy = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            if px[x, y] < thresh:
                minx = min(minx, x); miny = min(miny, y)
                maxx = max(maxx, x); maxy = max(maxy, y)
    return None if maxx < 0 else (minx, miny, maxx, maxy)


TEXT = "0.18ms"
print(f"\n== 候选字体渲染 `{TEXT}` w800/w700 的 宽高比 ==")
rows = []
for fn, w in [("Syne-VF.ttf", 800), ("Inter-VF.ttf", 800), ("SpaceGrotesk-VF.ttf", 700),
              ("Manrope-VF.ttf", 800), ("Outfit-VF.ttf", 800), ("PlusJakartaSans-VF.ttf", 800),
              ("NotoSansSC-Bold.otf", 700), ("NotoSansSC-Regular.otf", 400)]:
    f = ImageFont.truetype(os.path.join(FD, fn), 64)
    if "VF" in fn:
        try:
            f.set_variation_by_axes([w])
        except Exception:
            pass
    im = Image.new("L", (600, 140), 255)
    ImageDraw.Draw(im).text((10, 20), TEXT, font=f, fill=0)
    b = ink_bbox(im)
    gw, gh = b[2] - b[0] + 1, b[3] - b[1] + 1
    rows.append((fn, w, gw, gh, gw / gh, gh))
    print(f"  {fn:24s} w={w:3d}  ink {gw:3d}x{gh:3d}  w/h={gw/gh:.3f}")

# 稿
ren = Image.open(REN).convert("L")
b = ink_bbox(ren.crop((15, 20, 200, 80)))
gw, gh = b[2] - b[0] + 1, b[3] - b[1] + 1
print(f"\n  RENDER(稿) `0.18ms`  ink {gw}x{gh}  w/h={gw/gh:.3f}")
print("  说明：稿 = 目标；比稿更宽 ⇒ 更『扁』")
