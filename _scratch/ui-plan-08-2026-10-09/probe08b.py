# -*- coding: utf-8 -*-
"""08 softui：引擎页**逐元素**并排（稿 dp 矩形 ↔ 真机内容列归一化后同矩形）。

为什么不用分区色差：engine 稿不含 rail（S1），真机内容列被归一化到 1280 宽后，页面下方的
元素因换行差异**纵向错位**，分区比对只对页面上部有效 ⇒ 逐元素裁切更可靠。
"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402
from p3cmp import p3_to_srgb                     # noqa: E402

N = 8
OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-08-2026-10-09'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
S = 2.5
COL = (251, 3140)      # 横屏内容列（px）
TOP = 78               # 状态栏（px）
lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 15)

ren = pi.render('%s_tablet_wide_engine.png' % pi.spec(N)['id'])
dev = p3_to_srgb(os.path.join(pi.outdir(N), 'r2', 'wide_engine.png'))
# 内容列 → 归一化到 1280 宽
col = dev.crop((COL[0], TOP, COL[1], dev.size[1]))
scale = 1280.0 / col.width
norm = col.resize((1280, int(col.height * scale)), Image.LANCZOS)
norm.save(os.path.join(OUT, 'engine_norm_column.png'))
print('归一化内容列 =', norm.size, '（x 缩放 %.3f）' % scale)


def pair(name, box, zoom=1.4):
    """box 为稿 dp 矩形；真机取同一 dp 矩形（在归一化图上按 scale 换算 = ×2.5×scale）。"""
    x1, y1, x2, y2 = box
    k = S * scale
    rc = ren.crop(box)
    dc = norm.crop((int(x1 * k), int(y1 * k), int(x2 * k), int(y2 * k))).resize(rc.size, Image.LANCZOS)
    sz = (int(rc.width * zoom), int(rc.height * zoom))
    rc, dc = rc.resize(sz, Image.LANCZOS), dc.resize(sz, Image.LANCZOS)
    sh = Image.new('RGB', (sz[0] + 16, sz[1] * 2 + 48), (235, 235, 235))
    d = ImageDraw.Draw(sh)
    d.text((6, 4), name + '  上=稿 下=真机(P3→sRGB, 内容列归一化)', font=lab, fill=(0, 0, 0))
    sh.paste(rc, (8, 24))
    sh.paste(dc, (8, 24 + sz[1] + 8))
    p = os.path.join(OUT, name + '.png')
    sh.save(p)
    print('saved', p)


pair('N1_telemetry', (0, 8, 1280, 96), 1.0)
pair('N2_title_runcard', (0, 96, 1280, 250), 1.0)
pair('N3_kpi', (0, 250, 1280, 360), 1.0)
pair('N4_loaded_keepalive', (0, 355, 1280, 500), 1.0)
pair('N5_logcard', (0, 500, 1280, 620), 1.0)
