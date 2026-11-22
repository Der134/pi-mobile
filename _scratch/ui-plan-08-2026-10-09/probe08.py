# -*- coding: utf-8 -*-
"""08 softui：遥测块 / 模型键 / 工作区路径框 栅格取色 + 放大并排（P3 纠正）。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-08-2026-10-09'
os.makedirs(OUT, exist_ok=True)
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
D = os.path.join(pi.outdir(8), 'r2')
S, OFF = 2.5, 27
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)

renE = pi.render('softui_tablet_wide_engine.png')
ren4 = pi.render('softui_tablet_wide_4pane.png')
devE = p3_to_srgb(os.path.join(D, 'wide_engine.png'))
dev4 = p3_to_srgb(os.path.join(D, 'wide_4pane.png'))
devE.save(os.path.join(OUT, 'devE_sRGB.png'))


def grid(im, tag, x0, x1, y0, y1, stepx=40, stepy=10, scale=1.0, off=0):
    px = im.load()
    print('-- %s' % tag)
    for y in range(y0, y1 + 1, stepy):
        row = []
        for x in range(x0, x1 + 1, stepx):
            row.append(pi.hexs(px[int(x * scale), int((y + off) * scale)]))
        print('   y=%3d  %s' % (y, ' '.join(row)))


print('=== ① 引擎页遥测条（稿 y 15..90 / x 30..1250）===')
grid(renE, '稿 E', 30, 1250, 16, 88, 120, 18, 1.0, 0)
grid(devE, '机 E', 30, 1250, 16, 88, 120, 18, S, OFF)
print('\n=== ② 工作区路径框（稿 y 720..760 / x 40..600）===')
grid(renE, '稿 E', 40, 600, 720, 760, 80, 8, 1.0, 0)
grid(devE, '机 E', 40, 600, 720, 760, 80, 8, S, OFF)
print('\n=== ③ 模型键（4pane，稿 x 380..560 / y 50..72）===')
grid(ren4, '稿 4p', 380, 560, 50, 72, 30, 6, 1.0, 0)
grid(dev4, '机 4p', 380, 560, 50, 72, 30, 6, S, 31)


def pair(name, ren, dev, rbox, zoom=1.6, off=OFF):
    x1, y1, x2, y2 = rbox
    rc = ren.crop(rbox)
    dc = dev.crop((int(x1 * S), int((y1 + off) * S), int(x2 * S), int((y2 + off) * S))).resize(rc.size, Image.LANCZOS)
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


pair('A_telemetry_strip', renE, devE, (20, 10, 640, 95), 1.5)
pair('B_workdir', renE, devE, (20, 690, 660, 780), 1.5)
pair('C_header_row2', ren4, dev4, (350, 40, 990, 80), 1.8, 31)
pair('D_input', ren4, dev4, (350, 755, 990, 830), 1.5, 31)
pair('E_logblock', renE, devE, (20, 515, 1270, 660), 1.2)
