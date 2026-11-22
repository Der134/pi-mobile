# -*- coding: utf-8 -*-
"""A5：模型键 region 直方图（21/22 稿 vs 机），确认 chip 底色与字色。"""
import os
import sys
from collections import Counter

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
import tp
from p3cmp import p3_to_srgb

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
S, OFF = 2.5, 31
ID = {'21': 'pipoc', '22': 'pipog'}


def hist(img, x0, x1, y0, y1, k=1.0, off=0, topn=6):
    px = img.load()
    c = Counter()
    for x in range(int(x0 * k), int(x1 * k)):
        for y in range(int((y0 + off) * k), int((y1 + off) * k)):
            c[px[x, y][:3]] += 1
    tot = sum(c.values()) or 1
    return [(pi.hexs(k2), round(v / tot, 3)) for k2, v in c.most_common(topn)]


for n in (21, 22):
    tag = 'light' if n == 21 else 'dark'
    ren = Image.open(os.path.join(REND, '%s_tablet_wide_4pane.png' % ID['%02d' % n])).convert('RGB')
    dev = p3_to_srgb(os.path.join(tp.SHOTS, 'L%02d_%s_4pane.png' % (n, tag)))
    print('### %02d chip 区域 (x 360..585, y 50..73 dp)' % n)
    print('  稿:', hist(ren, 360, 585, 50, 73))
    print('  机:', hist(dev, 360, 585, 50, 73, S, OFF))
    print('  spec accent=%s' % pi.hexs(pi.spec(n)['accent']))
    print()
