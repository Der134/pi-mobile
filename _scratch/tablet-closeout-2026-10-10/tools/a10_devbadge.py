# -*- coding: utf-8 -*-
"""A10：真机侧徽标/模型键取色（19/20/21/22 四张已抓图），与稿对照。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
import tp
from p3cmp import p3_to_srgb

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
S, OFF = 2.5, 31
TAG = {19: 'fixed', 20: 'fixed', 21: 'light', 22: 'dark'}
ID = {19: 'brutalism', 20: 'skeuomorphic', 21: 'pipoc', 22: 'pipog'}

print('| 套 | 稿徽标 | 机徽标 | Δ | 稿模型键 | 机模型键 | Δ |')
print('|---|---|---|---|---|---|---|')
for n in (19, 20, 21, 22):
    ren = Image.open(os.path.join(REND, '%s_tablet_wide_4pane.png' % ID[n])).convert('RGB')
    dev = p3_to_srgb(os.path.join(tp.SHOTS, 'L%02d_%s_4pane.png' % (n, TAG[n])))
    rb = pi.med(ren, 1232, 34, 4)
    db = pi.med(dev, 1232 * S, (34 + OFF) * S, 8)
    rc = pi.med(ren, 400, 62, 5)
    dc = pi.med(dev, 400 * S, (62 + OFF) * S, 8)
    print('| %02d | %s | %s | %s | %s | %s | %s |' % (
        n, pi.hexs(rb), pi.hexs(db), pi.dmax(rb, db),
        pi.hexs(rc), pi.hexs(dc), pi.dmax(rc, dc)))
