# -*- coding: utf-8 -*-
"""A2：把 19/20 顶部带 + 22 模型键区域裁出来（稿/机并排）供目视定性。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
import tp
from p3cmp import p3_to_srgb

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
SH = tp.SHOTS
OUT = os.path.join(tp.OUT, 'crops')
os.makedirs(OUT, exist_ok=True)
S, OFF = 2.5, 31
ID = {'19': 'brutalism', '20': 'skeuomorphic', '21': 'pipoc', '22': 'pipog'}


def pair(n, tag, box_dp, name):
    """box_dp = (x0,y0,x1,y1) 稿 dp；真机同区域（y + OFF）。"""
    ren = Image.open(os.path.join(REND, '%s_tablet_wide_4pane.png' % ID['%02d' % n])).convert('RGB')
    dev = p3_to_srgb(os.path.join(SH, 'L%02d_%s_4pane.png' % (n, tag)))
    x0, y0, x1, y1 = box_dp
    a = ren.crop((int(x0 * S / 2.5 * 2.5), int(y0 * S), int(x1 * S), int(y1 * S))) \
        if False else ren.crop((x0, y0, x1, y1))
    b = dev.crop((int(x0 * S), int((y0 + OFF) * S), int(x1 * S), int((y1 + OFF) * S)))
    # 统一放大到同宽
    W = 1400
    a = a.resize((W, int(a.height * W / a.width)), Image.LANCZOS)
    b = b.resize((W, int(b.height * W / b.width)), Image.LANCZOS)
    canvas = Image.new('RGB', (W, a.height + b.height + 12), (255, 0, 0))
    canvas.paste(a, (0, 0))
    canvas.paste(b, (0, a.height + 12))
    p = os.path.join(OUT, name)
    canvas.save(p)
    print('saved %s  (上=稿 %sx%s / 下=机)' % (p, a.width, a.height))


# 顶部带（含页头 + 工作区路径框 + 输入 pill 区）
pair(19, 'fixed', (456, 0, 1280, 200), 'p19_top.png')
pair(20, 'fixed', (456, 0, 1280, 200), 'p20_top.png')
# 模型键区域（页头左半）
pair(22, 'dark', (456, 20, 900, 90), 'p22_chip.png')
pair(21, 'light', (456, 20, 900, 90), 'p21_chip.png')
