# -*- coding: utf-8 -*-
"""07：4pane（两侧都含 rail ⇒ 1:1 可比）关键区放大并排。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-07-2026-10-09'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
D = os.path.join(pi.outdir(7), 'r2fix')
S, OFF = 2.5, 31
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)
ren = pi.render('dimensional_tablet_wide_4pane.png')
dev = p3_to_srgb(os.path.join(D, 'wide_4pane.png'))


def pair(name, rbox, zoom=1.6):
    x1, y1, x2, y2 = rbox
    rc = ren.crop(rbox)
    dc = dev.crop((int(x1 * S), int((y1 + OFF) * S), int(x2 * S), int((y2 + OFF) * S))).resize(rc.size, Image.LANCZOS)
    sz = (int(rc.width * zoom), int(rc.height * zoom))
    rc, dc = rc.resize(sz, Image.LANCZOS), dc.resize(sz, Image.LANCZOS)
    sh = Image.new('RGB', (sz[0] + 16, sz[1] * 2 + 48), (235, 235, 235))
    d = ImageDraw.Draw(sh)
    d.text((6, 4), name + '  上=稿 下=真机(P3→sRGB)', font=lab, fill=(0, 0, 0))
    sh.paste(rc, (8, 24))
    sh.paste(dc, (8, 24 + sz[1] + 8))
    p = os.path.join(OUT, name + '.png')
    sh.save(p)
    print('saved', p)


pair('Q1_engine_column', (960, 230, 1280, 700), 1.2)
pair('Q2_engine_column2', (960, 400, 1280, 620), 1.8)
pair('Q3_chat_toolcard', (350, 250, 990, 420), 1.3)
pair('Q4_header_row1', (350, 15, 990, 45), 1.8)
pair('Q5_session_pane', (76, 10, 345, 300), 1.4)
