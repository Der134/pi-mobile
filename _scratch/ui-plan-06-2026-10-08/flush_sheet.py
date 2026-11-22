# -*- coding: utf-8 -*-
"""F-21 交付图：稿 / 改前 v1.1.61 / 改后 v1.1.63 三者并排（页头第 2 行整条）。

坐标：稿 1 像素 = 1dp；真机 ×2.5 + 状态栏偏移 31dp。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402

B = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat'
OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-06-2026-10-08'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S, OFF = 2.5, 31
BOX = (340, 36, 1010, 84)      # 稿坐标（dp）
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 17)


def dcrop(path):
    im = Image.open(path).convert('RGB')
    x1, y1, x2, y2 = BOX
    return im.crop((int(x1 * S), int((y1 + OFF) * S), int(x2 * S), int((y2 + OFF) * S)))


tiles = [
    ('稿 RENDER（间距 19.0dp）', pi.render('flat_tablet_wide_4pane.png').crop(BOX)),
    ('改前 v1.1.61（间距 127.2dp）', dcrop(os.path.join(B, r'r2fix2\wide_4pane.png'))),
    ('改后 v1.1.63（间距 19.2dp）', dcrop(os.path.join(B, r'r4\wide_4pane.png'))),
    ('改后 v1.1.63 · 21 pipoc（19.2dp）', dcrop(os.path.join(B, r'r4\cross_21.png'))),
]
Z = 1.55
rows = []
for name, im in tiles:
    rows.append((name, im.resize((int(im.width / S * Z) if im.width > 1200 else int(im.width * Z),
                                  int(im.height / S * Z) if im.height > 200 else int(im.height * Z)),
                                 Image.LANCZOS)))
W = max(r[1].width for r in rows) + 24
H = sum(r[1].height + 36 for r in rows) + 14
sheet = Image.new('RGB', (W, H), (242, 242, 242))
d = ImageDraw.Draw(sheet)
y = 8
for name, im in rows:
    d.text((12, y), name, font=lab, fill=(185, 0, 90))
    sheet.paste(im, (12, y + 22))
    y += im.height + 36
p = os.path.join(OUT, 'flush_fix_triple.png')
sheet.save(p)
print('saved', p, sheet.size)
