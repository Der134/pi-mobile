# -*- coding: utf-8 -*-
"""07：内嵌自检块 / 工作区路径框 / 引擎栏 telemetry+按钮：稿 vs 真机（P3 纠正）放大并排。

portrait 稿不含 rail（S1）⇒ 按「内容列归一化」裁切：裁掉 rail 后同宽比对。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-07-2026-10-09'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
D = os.path.join(pi.outdir(7), 'r2fix')
S = 2.5
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)

renP = pi.render('dimensional_tablet_portrait.png')          # 854x1280，无 rail
devP = p3_to_srgb(os.path.join(D, 'portrait_top.png'))       # 2136x3200，含 rail
renE = pi.render('dimensional_tablet_wide_engine.png')
devE = p3_to_srgb(os.path.join(D, 'wide_engine.png'))


def pair(name, ren, dev, rbox, dbox, zoom=1.6):
    rc = ren.crop(rbox)
    dc = dev.crop(dbox).resize(rc.size, Image.LANCZOS)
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


# portrait：真机内容列（去 rail）= x 251..2075px（MEMORY 实测），稿 0..854dp
# 稿的 y 与真机 y 对应：真机 y_px = (y_dp + 46)*2.5
def dbox_port(x0, y0, x1, y1):
    return (int((251 + x0 * 730 / 854)), int((y0 + 46) * S),
            int((251 + x1 * 730 / 854)), int((y1 + 46) * S))


pair('P1_selftest', renP, devP, (0, 870, 854, 935), dbox_port(0, 870, 854, 935), 1.2)
pair('P2_workdir', renP, devP, (0, 745, 854, 800), dbox_port(0, 745, 854, 800), 1.4)
pair('P3_logcard', renP, devP, (0, 570, 854, 700), dbox_port(0, 570, 854, 700), 1.3)
# engine（横屏，稿不含 rail）：真机 x 251..3140px
pair('E1_enginehead', renE, devE, (0, 100, 700, 240),
     (251, int((100 + 27) * S), 251 + int(700 * S), int((240 + 27) * S)), 1.4)
pair('E2_enginecol', renE, devE, (960, 250, 1280, 700),
     (251 + int(960 * S), int((250 + 27) * S), 251 + int(1280 * S), int((700 + 27) * S)), 1.3)
