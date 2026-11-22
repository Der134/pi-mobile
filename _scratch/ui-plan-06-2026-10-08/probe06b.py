# -*- coding: utf-8 -*-
"""06 flat：按钮组 / 工作区路径框 / 页头指标 三处放大并排（稿 vs 真机）。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image, ImageDraw, ImageFont      # noqa: E402
import pi                                        # noqa: E402

OUT = r'F:\workspace\pi-mobile\_scratch\ui-plan-06-2026-10-08'
FD = r'F:\workspace\pi-mobile\pipocket\app\assets\fonts'
D = r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\06-flat\r2'

eng = Image.open(os.path.join(D, 'wide_engine_top.png')).convert('RGB')
pane = Image.open(os.path.join(D, 'wide_4pane.png')).convert('RGB')
r4 = pi.render('flat_tablet_wide_4pane.png')
re_ = pi.render('flat_tablet_wide_engine.png')


def pair(name, render, dev, rbox, off=27, zoom=1.8):
    x1, y1, x2, y2 = rbox
    rc = render.crop(rbox)
    dc = dev.crop((int(x1 * 2.5), int((y1 + off) * 2.5), int(x2 * 2.5), int((y2 + off) * 2.5))).resize(rc.size, Image.LANCZOS)
    sz = (int(rc.width * zoom), int(rc.height * zoom))
    rc, dc = rc.resize(sz, Image.LANCZOS), dc.resize(sz, Image.LANCZOS)
    sheet = Image.new('RGB', (sz[0] + 16, sz[1] * 2 + 48), (235, 235, 235))
    dr = ImageDraw.Draw(sheet)
    lab = ImageFont.truetype(FD + r'\NotoSansSC-Regular.otf', 16)
    dr.text((6, 4), name + '  上=稿 下=真机', font=lab, fill=(0, 0, 0))
    sheet.paste(rc, (8, 24))
    sheet.paste(dc, (8, 24 + sz[1] + 8))
    p = os.path.join(OUT, name + '.png')
    sheet.save(p)
    print('saved', p, sz)


# 引擎页：运行卡按钮行
pair('F_engine_buttons', re_, eng, (940, 175, 1270, 232), zoom=2.2)
# 四栏：右栏四按钮（含停止引擎）
pair('G_pane_buttons', r4, pane, (950, 650, 1275, 845), off=31, zoom=1.5)
# 四栏：页头第 2 行（模型键 + 三项指标）
pair('H_header_row2', r4, pane, (350, 35, 990, 80), off=31, zoom=2.0)
# 引擎页：工作区路径框
pair('I_workdir', re_, eng, (30, 700, 700, 760), zoom=1.6)
# 四栏：工具卡（含入参条）—— 稿有内容，真机空会话（仅取稿侧）
r4.crop((350, 440, 990, 560)).resize((1280, 240), Image.LANCZOS).save(os.path.join(OUT, 'J_toolcard_render.png'))
print('saved J_toolcard_render.png')
