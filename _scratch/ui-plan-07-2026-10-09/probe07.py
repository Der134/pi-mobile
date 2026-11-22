# -*- coding: utf-8 -*-
"""07 dimensional：关键元素的**栅格取色**（稿 vs 真机 P3→sRGB）+ 放大并排。

目的：① 输入区底（稿白 vs 真机灰，Δ29 已知残余）到底差在哪、是渐变还是取到阴影；
      ② 模型键（稿 #5D97F5 vs 真机 #2563EB）是不是稿里的渐变；
      ③ 会话卡选中态、工具卡、日志块。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import numpy as np                               # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-07-2026-10-09'
os.makedirs(OUT, exist_ok=True)
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
N = 7
D = os.path.join(pi.outdir(N), 'r2fix')
S, OFF = 2.5, 31

ren4 = pi.render('dimensional_tablet_wide_4pane.png')
renE = pi.render('dimensional_tablet_wide_engine.png')
dev4 = p3_to_srgb(os.path.join(D, 'wide_4pane.png'))
devE = p3_to_srgb(os.path.join(D, 'wide_engine.png'))
dev4.save(os.path.join(OUT, 'dev4_sRGB.png'))
devE.save(os.path.join(OUT, 'devE_sRGB.png'))


def grid(im, tag, x0, x1, y0, y1, step=10):
    px = im.load()
    print('-- %s（x %d..%d, y %d..%d，每 %ddp）' % (tag, x0, x1, y0, y1, step))
    for y in range(y0, y1 + 1, step):
        row = []
        for x in range(x0, x1 + 1, step):
            row.append(pi.hexs(px[x, y]))
        print('   y=%3d  %s' % (y, ' '.join(row)))


print('=== ① 输入区（稿 y 780..810 / x 400..900）===')
grid(ren4, '稿', 400, 900, 780, 810, 100)
grid(dev4, '机', int(400 * S), int(900 * S), int((780 + OFF) * S), int((810 + OFF) * S), int(100 * S))

print('\n=== ② 模型键 = 稿 x 380..550, y 50..70 ===')
grid(ren4, '稿', 380, 550, 50, 70, 20)
grid(dev4, '机', int(380 * S), int(550 * S), int((50 + OFF) * S), int((70 + OFF) * S), int(20 * S))

print('\n=== ③ 会话卡（选中态）稿 x 90..320, y 130..175 ===')
grid(ren4, '稿', 90, 320, 130, 175, 40)
grid(dev4, '机', int(90 * S), int(320 * S), int((130 + OFF) * S), int((175 + OFF) * S), int(40 * S))

# ---- 放大并排 ----
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)


def pair(name, ren, dev, rbox, zoom=1.8, off=OFF):
    x1, y1, x2, y2 = rbox
    rc = ren.crop(rbox)
    dc = dev.crop((int(x1 * S), int((y1 + off) * S), int(x2 * S), int((y2 + off) * S))).resize(rc.size, Image.LANCZOS)
    sz = (int(rc.width * zoom), int(rc.height * zoom))
    rc, dc = rc.resize(sz, Image.LANCZOS), dc.resize(sz, Image.LANCZOS)
    sheet = Image.new('RGB', (sz[0] + 16, sz[1] * 2 + 48), (235, 235, 235))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 4), name + '  上=稿 下=真机(P3→sRGB)', font=lab, fill=(0, 0, 0))
    sheet.paste(rc, (8, 24))
    sheet.paste(dc, (8, 24 + sz[1] + 8))
    p = os.path.join(OUT, name + '.png')
    sheet.save(p)
    print('saved', p)


pair('A_input_area', ren4, dev4, (350, 760, 990, 830), 1.6)
pair('B_header_row2', ren4, dev4, (350, 40, 990, 80), 2.0)
pair('C_session_selected', ren4, dev4, (80, 110, 340, 200), 2.2)
pair('D_log_block', renE, devE, (20, 520, 1270, 660), 1.2)
pair('E_workdir', renE, devE, (20, 690, 700, 770), 1.5)
