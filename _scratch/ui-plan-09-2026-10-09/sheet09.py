# -*- coding: utf-8 -*-
"""09 oled 交付图：① 卡片表面（稿/改前/改后）② 会话栏搜索框 ③ F-28 跨主题抽检（22/14/17）。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-09-2026-10-09'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S, OFF = 2.5, 31
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 15)
B = os.path.join(pi.outdir(9))
ren9 = pi.render('oled_tablet_wide_4pane.png')
pre9 = p3_to_srgb(os.path.join(B, 'r2fix', 'wide_4pane.png'))
post9 = p3_to_srgb(os.path.join(B, 'r2fix2', 'wide_4pane.png'))


def devc(img, box):
    x1, y1, x2, y2 = box
    return img.crop((int(x1 * S), int((y1 + OFF) * S), int(x2 * S), int((y2 + OFF) * S)))


def row(title, tiles, w=520):
    ims = []
    for t, im in tiles:
        ims.append((t, im.resize((w, max(1, int(im.height * w / im.width))), Image.LANCZOS)))
    h = max(im.height for _, im in ims)
    sh = Image.new('RGB', ((w + 10) * len(ims) + 12, h + 46), (55, 55, 55))
    d = ImageDraw.Draw(sh)
    d.text((10, 6), title, font=lab, fill=(235, 235, 235))
    x = 12
    for t, im in ims:
        d.text((x, 24), t, font=lab, fill=(190, 190, 190))
        sh.paste(im, (x, 42))
        x += w + 10
    return sh


sheets = []
# ① 卡片表面（引擎栏 运行时/已加载 卡）
B1 = (1000, 100, 1280, 330)
sheets.append(row('① F-26 卡片表面（引擎栏卡）', [
    ('稿 #101014', ren9.crop(B1)), ('改前 v1.1.65 (#05080A)', devc(pre9, B1)),
    ('改后 v1.1.66 (#101014)', devc(post9, B1))], 420))
# ② 会话栏搜索框
B2 = (90, 45, 340, 95)
sheets.append(row('② F-28 会话栏搜索框', [
    ('稿 #101014', ren9.crop(B2)), ('改前 v1.1.65（纯黑=画布）', devc(pre9, B2)),
    ('改后 v1.1.66 (#101014)', devc(post9, B2))], 420))
# ③ F-28 跨主题抽检
tiles = []
for n in (22, 14, 17):
    ren = pi.render('%s_tablet_wide_4pane.png' % pi.spec(n)['id'])
    dev = p3_to_srgb(os.path.join(B, 'r2fix2', 'pane_%02d.png' % n))
    tiles.append(('%02d 稿' % n, ren.crop(B2)))
    tiles.append(('%02d 机' % n, devc(dev, B2)))
sheets.append(row('③ F-28 跨主题抽检（22/14/17 会话栏搜索框：左稿右机）', tiles, 300))

W = max(s.width for s in sheets) + 16
H = sum(s.height + 14 for s in sheets) + 10
out = Image.new('RGB', (W, H), (40, 40, 40))
y = 6
for s in sheets:
    out.paste(s, (8, y))
    y += s.height + 14
p = os.path.join(OUT, 'F26-F28_before_after.png')
out.save(p)
print('saved', p, out.size)
