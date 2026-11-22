# -*- coding: utf-8 -*-
"""A4：模型键（chip）横扫描 —— 稿 vs 机 的底色/文字色（21/22 对照）。"""
import os
import sys

sys.path.insert(0, r'F:\workspace\pi-mobile\_scratch\scheme-sweep-2026-10-08\tools')

from PIL import Image

import pi
import tp
from p3cmp import p3_to_srgb

REND = r'F:\workspace\pi-mobile\UI-Design-Gemini\renders'
S, OFF = 2.5, 31
ID = {'21': 'pipoc', '22': 'pipog'}


def runs(img, y, x0, x1, k=1.0, off=0, tol=6, minlen=3):
    """横扫描线上按颜色分run。"""
    px = img.load()
    out = []
    cur = None
    cnt = 0
    start = None
    for x in range(int(x0 * k), min(int(x1 * k), img.size[0])):
        v = px[x, int((y + off) * k)][:3]
        if cur is not None and pi.dmax(v, cur) <= tol:
            cnt += 1
        else:
            if cur is not None and cnt >= minlen:
                out.append((pi.hexs(cur), round(start / k, 1), round((x - 1) / k, 1), cnt))
            cur, cnt, start = v, 1, x
    if cur is not None and cnt >= minlen:
        out.append((pi.hexs(cur), round(start / k, 1), round(x1, 1), cnt))
    return out


for n in (21, 22):
    tag = 'light' if n == 21 else 'dark'
    ren = Image.open(os.path.join(REND, '%s_tablet_wide_4pane.png' % ID['%02d' % n])).convert('RGB')
    dev = p3_to_srgb(os.path.join(tp.SHOTS, 'L%02d_%s_4pane.png' % (n, tag)))
    print('### %02d %s（模型键行 y=62dp，x 330→760dp）' % (n, ID['%02d' % n]))
    print('稿 runs:', runs(ren, 62, 330, 760))
    print('机 runs:', runs(dev, 62, 330, 760, S, OFF))
    # 文字色：chip 内文字行 y=60dp 取最暗/最亮像素
    def textcolor(img, k=1.0, off=0):
        px = img.load()
        vals = [px[x, int((y + off) * k)][:3]
                for x in range(int(350 * k), int(600 * k))
                for y in (56, 60, 64)]
        lum = sorted(vals, key=lambda c: sum(c))
        return pi.hexs(lum[0]), pi.hexs(lum[-1])
    print('稿 chip 内 最暗/最亮:', textcolor(ren))
    print('机 chip 内 最暗/最亮:', textcolor(dev, S, OFF))
    print()
print('spec 21 accent=%s accentContrast=%s' % (pi.hexs(pi.spec(21)['accent']), pi.hexs(pi.spec(21)['accentContrast'])))
print('spec 22 accent=%s accentContrast=%s' % (pi.hexs(pi.spec(22)['accent']), pi.hexs(pi.spec(22)['accentContrast'])))
