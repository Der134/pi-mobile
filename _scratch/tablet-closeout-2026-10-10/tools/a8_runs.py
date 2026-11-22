# -*- coding: utf-8 -*-
"""A8：22 暗变体 头行（y=62dp）全宽色带 runs 对照 —— 逐个元素底色。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
import tp
from p3cmp import p3_to_srgb

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
S, OFF = 2.5, 31
ren = Image.open(os.path.join(REND, 'pipog_tablet_wide_4pane.png')).convert('RGB')
dev = p3_to_srgb(os.path.join(tp.SHOTS, 'L22_dark_4pane.png'))
ren21 = Image.open(os.path.join(REND, 'pipoc_tablet_wide_4pane.png')).convert('RGB')
dev21 = p3_to_srgb(os.path.join(tp.SHOTS, 'L21_light_4pane.png'))


def runs(img, y, x0, x1, k=1.0, off=0, tol=4, minlen=5):
    px = img.load()
    out, cur, cnt, start = [], None, 0, None
    for x in range(int(x0 * k), min(int(x1 * k), img.size[0])):
        v = px[x, int((y + off) * k)][:3]
        if cur is not None and pi.dmax(v, cur) <= tol:
            cnt += 1
        else:
            if cur is not None and cnt >= minlen:
                out.append((pi.hexs(cur), round(start / k, 1), round((x - 1) / k, 1)))
            cur, cnt, start = v, 1, x
    if cur is not None and cnt >= minlen:
        out.append((pi.hexs(cur), round(start / k, 1), round(x1, 1)))
    return out


print('### 22 pipog 暗 · 头行 y=62dp（x 340→1280dp）')
print('稿:', runs(ren, 62, 340, 1280))
print('机:', runs(dev, 62, 340, 1280, S, OFF))
print()
print('### 22 pipog 暗 · 引擎栏页头 y=45dp')
print('稿:', runs(ren, 45, 975, 1280))
print('机:', runs(dev, 45, 975, 1280, S, OFF))
print()
print('### 21 pipoc 亮 · 头行 y=62dp（对照，应一致）')
print('稿:', runs(ren21, 62, 340, 1280))
print('机:', runs(dev21, 62, 340, 1280, S, OFF))
