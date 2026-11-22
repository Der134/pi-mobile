# -*- coding: utf-8 -*-
"""A6：22 暗变体 π logo（brandBg）真机取值 + 头行色带 runs 对照。"""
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

ren = Image.open(os.path.join(REND, 'pipog_tablet_wide_4pane.png')).convert('RGB')
dev = p3_to_srgb(os.path.join(tp.SHOTS, 'L22_dark_4pane.png'))


def med(img, cx, cy, r=6, k=1.0, off=0):
    px = img.load()
    vals = [px[x, y][:3]
            for x in range(int((cx - r) * k), int((cx + r) * k))
            for y in range(int((cy - r + off) * k), int((cy + r + off) * k))]
    vals.sort()
    return vals[len(vals) // 2]


print('π logo 底（rail 顶部 x=34,y=38dp）: 稿 %s | 机 %s' % (
    pi.hexs(med(ren, 34, 38)), pi.hexs(med(dev, 34, 38, k=S, off=OFF))))
print('π logo 底（x=34,y=52dp）      : 稿 %s | 机 %s' % (
    pi.hexs(med(ren, 34, 52)), pi.hexs(med(dev, 34, 52, k=S, off=OFF))))
print()

print('头行色带（y 50..73dp, x 340..975dp）主要色：')
for lb, img, k, off in (('稿', ren, 1.0, 0), ('机', dev, S, OFF)):
    c = Counter()
    px = img.load()
    for x in range(int(340 * k), int(975 * k), 2):
        for y in range(int((50 + off) * k), int((73 + off) * k), 2):
            c[px[x, y][:3]] += 1
    tot = sum(c.values())
    print('  %s: %s' % (lb, ', '.join('%s×%s' % (pi.hexs(a), round(b / tot, 3)) for a, b in c.most_common(9))))
