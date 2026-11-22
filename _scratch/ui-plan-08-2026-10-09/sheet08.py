# -*- coding: utf-8 -*-
"""08 softui 交付图：三处修复的 稿 / 改前 v1.1.64 / 改后 v1.1.65 并排。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-08-2026-10-09'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S, OFF = 2.5, 31
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)
B = os.path.join(pi.outdir(8))
ren4 = pi.render('softui_tablet_wide_4pane.png')
renE = pi.render('softui_tablet_wide_engine.png')
renP = pi.render('softui_tablet_portrait.png')
pre4 = p3_to_srgb(os.path.join(B, 'r2', 'wide_4pane.png'))
post4 = p3_to_srgb(os.path.join(B, 'r2fix', 'wide_4pane.png'))
preP = p3_to_srgb(os.path.join(B, 'r2', 'portrait_top.png'))
postP = p3_to_srgb(os.path.join(B, 'r2fix', 'portrait_top.png'))


def rbox(ren, box):
    return ren.crop(box)


def dbox(img, box, off=OFF):
    x1, y1, x2, y2 = box
    return img.crop((int(x1 * S), int((y1 + off) * S), int(x2 * S), int((y2 + off) * S)))


def row(name, tiles, target_w=760, zoom=1.0):
    ims = []
    for t, im in tiles:
        if im.width != target_w:
            im = im.resize((target_w, max(1, int(im.height * target_w / im.width))), Image.LANCZOS)
        ims.append((t, im))
    h = max(im.height for _, im in ims)
    sheet = Image.new('RGB', ((target_w + 10) * len(ims) + 12, h + 46), (240, 240, 240))
    d = ImageDraw.Draw(sheet)
    d.text((10, 6), name, font=lab, fill=(180, 0, 90))
    x = 12
    for t, im in ims:
        d.text((x, 24), t, font=lab, fill=(60, 60, 60))
        sheet.paste(im, (x, 42))
        x += target_w + 10
    return sheet


sheets = []
# ① 遥测条（4pane 右栏小块）：稿 / 改前 / 改后
B1 = (960, 430, 1280, 500)
sheets.append(row('① F-23 遥测块底色（右栏三块）', [
    ('稿', rbox(ren4, B1)), ('改前 v1.1.64 (#EDF1F7=画布)', dbox(pre4, B1)),
    ('改后 v1.1.65 (#E4E9F2=pane)', dbox(post4, B1))], 420, 1.5))
# ② 输入区「＋」圆钮
B2 = (350, 725, 700, 800)
sheets.append(row('② F-25 输入区「＋」圆钮底色', [
    ('稿', rbox(ren4, B2)), ('改前 v1.1.64（粉）', dbox(pre4, B2)),
    ('改后 v1.1.65（画布色）', dbox(post4, B2))], 420, 1.5))
# ③ 工作区路径框（竖屏；稿 dp 坐标，真机 px 坐标）
DP = (20, 712, 640, 762)          # 稿：工作区框
PX = (300, 2412, 1900, 2504)      # 真机竖屏：同一框（px）
sheets.append(row('③ F-24 工作区路径框（竖屏）', [
    ('稿 #DBE1EC', renP.crop(DP)),
    ('改前 v1.1.64（粉 #FDE2E4）', preP.crop(PX)),
    ('改后 v1.1.65（#DBE1EC = 稿）', postP.crop(PX))], 560))

W = max(s.width for s in sheets) + 16
H = sum(s.height + 14 for s in sheets) + 10
out = Image.new('RGB', (W, H), (250, 250, 250))
y = 6
for s in sheets:
    out.paste(s, (8, y))
    y += s.height + 14
p = os.path.join(OUT, 'F23-24-25_before_after.png')
out.save(p)
print('saved', p, out.size)
