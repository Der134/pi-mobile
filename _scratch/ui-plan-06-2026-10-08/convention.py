# -*- coding: utf-8 -*-
"""把若干套 4pane 的右栏按钮栈裁出来拼一图（目视判定「停止引擎」是否红色 = 体系约定）。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-06-2026-10-08'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
ROWS = [('01 bento', 'bento'), ('06 flat', 'flat'), ('07 dimensional', 'dimensional'),
        ('12 story', 'story'), ('16 memphis', 'memphis'), ('21 pipoc', 'pipoc')]
BOX = (960, 650, 1275, 850)
Z = 1.5
tiles = []
for label, sid in ROWS:
    p = os.path.join(REND, '%s_tablet_wide_4pane.png' % sid)
    if not os.path.exists(p):
        print('missing', p)
        continue
    t = Image.open(p).convert('RGB').crop(BOX)
    t = t.resize((int(t.width * Z), int(t.height * Z)), Image.LANCZOS)
    tiles.append((label, t))

W = max(t.width for _, t in tiles) * len(tiles) + 12 * (len(tiles) + 1)
H = max(t.height for _, t in tiles) + 34
sheet = Image.new('RGB', (W, H), (240, 240, 240))
d = ImageDraw.Draw(sheet)
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)
x = 12
for label, t in tiles:
    d.text((x, 6), label, font=lab, fill=(180, 0, 90))
    sheet.paste(t, (x, 28))
    x += t.width + 12
p = os.path.join(OUT, 'K_pane_button_convention.png')
sheet.save(p)
print('saved', p, sheet.size)
